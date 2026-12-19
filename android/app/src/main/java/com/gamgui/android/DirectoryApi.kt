package com.gamgui.android

import org.json.JSONArray
import org.json.JSONObject
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder

data class DirectoryPage<T>(
    val items: List<T>,
    val nextPageToken: String?,
)

data class WorkspaceUser(
    val name: String,
    val email: String,
    val organizationalUnit: String,
    val suspended: Boolean,
)

data class OrganizationalUnit(
    val name: String,
    val path: String,
)

class DirectoryApi {
    fun users(accessToken: String, pageToken: String?): DirectoryPage<WorkspaceUser> {
        val json = get(
            accessToken,
            "/users",
            mapOf(
                "customer" to "my_customer",
                "maxResults" to "100",
                "orderBy" to "email",
                "projection" to "basic",
                "pageToken" to pageToken,
            ),
        )
        return DirectoryPage(
            items = json.optJSONArray("users").toObjects { user ->
                val name = user.optJSONObject("name")
                WorkspaceUser(
                    name = listOf(
                        name?.optString("givenName").orEmpty(),
                        name?.optString("familyName").orEmpty(),
                    ).filter(String::isNotBlank).joinToString(" ")
                        .ifBlank { user.optString("primaryEmail") },
                    email = user.optString("primaryEmail"),
                    organizationalUnit = user.optString("orgUnitPath", "/"),
                    suspended = user.optBoolean("suspended"),
                )
            },
            nextPageToken = json.optString("nextPageToken").takeIf(String::isNotBlank),
        )
    }

    fun organizationalUnits(accessToken: String): DirectoryPage<OrganizationalUnit> {
        val json = get(
            accessToken,
            "/customer/my_customer/orgunits",
            mapOf("type" to "all"),
        )
        return DirectoryPage(
            items = json.optJSONArray("organizationUnits").toObjects { unit ->
                OrganizationalUnit(
                    name = unit.optString("name"),
                    path = unit.optString("orgUnitPath", "/"),
                )
            },
            nextPageToken = null,
        )
    }

    private fun get(
        accessToken: String,
        endpoint: String,
        parameters: Map<String, String?>,
    ): JSONObject {
        val query = parameters
            .mapNotNull { (key, value) ->
                value?.let { "${encode(key)}=${encode(it)}" }
            }
            .joinToString("&")
        val connection = (URL("$BASE_URL$endpoint?$query").openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            connectTimeout = 15_000
            readTimeout = 30_000
            setRequestProperty("Authorization", "Bearer $accessToken")
            setRequestProperty("Accept", "application/json")
        }

        try {
            val status = connection.responseCode
            val body = (if (status in 200..299) connection.inputStream else connection.errorStream)
                ?.bufferedReader(Charsets.UTF_8)
                ?.use { it.readText() }
                .orEmpty()
            if (status !in 200..299) {
                val message = runCatching {
                    JSONObject(body).optJSONObject("error")?.optString("message")
                }.getOrNull().orEmpty()
                throw DirectoryApiException(
                    status,
                    message.ifBlank { "Google Directory API returned HTTP $status." },
                )
            }
            return JSONObject(body)
        } finally {
            connection.disconnect()
        }
    }

    private fun encode(value: String): String =
        URLEncoder.encode(value, "UTF-8")

    private inline fun <T> JSONArray?.toObjects(transform: (JSONObject) -> T): List<T> {
        if (this == null) return emptyList()
        return List(length()) { index -> transform(getJSONObject(index)) }
    }

    companion object {
        private const val BASE_URL = "https://admin.googleapis.com/admin/directory/v1"
    }
}

class DirectoryApiException(
    val statusCode: Int,
    message: String,
) : IOException(message)
