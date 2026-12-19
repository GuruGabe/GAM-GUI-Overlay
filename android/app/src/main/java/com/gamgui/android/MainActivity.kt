package com.gamgui.android

import android.app.Activity
import android.content.Intent
import android.content.IntentSender
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.View
import android.view.WindowInsets
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import com.google.android.gms.auth.api.identity.AuthorizationRequest
import com.google.android.gms.auth.api.identity.Identity
import com.google.android.gms.common.api.ApiException
import com.google.android.gms.common.api.Scope
import java.util.concurrent.Executors

class MainActivity : Activity() {
    private val api = DirectoryApi()
    private val worker = Executors.newSingleThreadExecutor()
    private val mainHandler = Handler(Looper.getMainLooper())

    private lateinit var signInButton: Button
    private lateinit var refreshButton: Button
    private lateinit var loadMoreButton: Button
    private lateinit var usersTab: Button
    private lateinit var orgUnitsTab: Button
    private lateinit var searchField: EditText
    private lateinit var statusText: TextView
    private lateinit var rows: LinearLayout

    private var accessToken: String? = null
    private var selectedTab = Tab.USERS
    private var userPageToken: String? = null
    private var orgUnitPageToken: String? = null
    private var loading = false
    private val users = mutableListOf<WorkspaceUser>()
    private val organizationalUnits = mutableListOf<OrganizationalUnit>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        buildScreen()
        render()
    }

    override fun onDestroy() {
        worker.shutdownNow()
        super.onDestroy()
    }

    @Deprecated("Google Identity's authorization flow currently returns through onActivityResult.")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode != AUTHORIZATION_REQUEST) return
        if (resultCode != Activity.RESULT_OK || data == null) {
            signInButton.isEnabled = true
            showError("Google authorization was cancelled or returned no result.")
            return
        }

        try {
            val result = Identity.getAuthorizationClient(this).getAuthorizationResultFromIntent(data)
            val token = result.accessToken
            if (token.isNullOrBlank()) {
                signInButton.isEnabled = true
                showError("Google did not return an access token. Try signing in again.")
            } else {
                accessToken = token
                resetAndLoad()
            }
        } catch (error: ApiException) {
            signInButton.isEnabled = true
            showError("Google authorization failed: ${error.statusCode}.")
        }
    }

    private fun buildScreen() {
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(20), dp(20), dp(16))
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            window.setDecorFitsSystemWindows(false)
            val left = root.paddingLeft
            val top = root.paddingTop
            val right = root.paddingRight
            val bottom = root.paddingBottom
            root.setOnApplyWindowInsetsListener { view, insets ->
                val bars = insets.getInsets(WindowInsets.Type.systemBars())
                view.setPadding(left + bars.left, top + bars.top, right + bars.right, bottom + bars.bottom)
                insets
            }
        }
        setContentView(root)

        root.addView(TextView(this).apply {
            text = "GAMGUI"
            textSize = 28f
            setTextColor(0xFF182230.toInt())
        })
        root.addView(TextView(this).apply {
            text = "Google Workspace directory"
            textSize = 16f
            setTextColor(0xFF475467.toInt())
            setPadding(0, 0, 0, dp(12))
        })

        signInButton = Button(this).apply {
            text = "Connect Workspace account"
            setOnClickListener { authorize() }
        }
        root.addView(signInButton, matchWidth())

        val tabs = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
        }
        usersTab = Button(this).apply {
            text = "Users"
            setOnClickListener { selectTab(Tab.USERS) }
        }
        orgUnitsTab = Button(this).apply {
            text = "Organizational units"
            setOnClickListener { selectTab(Tab.ORG_UNITS) }
        }
        tabs.addView(usersTab, LinearLayout.LayoutParams(0, dp(52), 1f))
        tabs.addView(orgUnitsTab, LinearLayout.LayoutParams(0, dp(52), 1f))
        root.addView(tabs)

        searchField = EditText(this).apply {
            hint = "Filter loaded results"
            singleLine = true
            visibility = View.GONE
            addTextChangedListener(SimpleTextWatcher { renderRows() })
        }
        root.addView(searchField, matchWidth())

        val actions = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
        }
        refreshButton = Button(this).apply {
            text = "Refresh"
            setOnClickListener { resetAndLoad() }
        }
        loadMoreButton = Button(this).apply {
            text = "Load more"
            setOnClickListener { loadNextPage() }
        }
        actions.addView(refreshButton, LinearLayout.LayoutParams(0, dp(52), 1f))
        actions.addView(loadMoreButton, LinearLayout.LayoutParams(0, dp(52), 1f))
        root.addView(actions)

        statusText = TextView(this).apply {
            textSize = 14f
            setTextColor(0xFF475467.toInt())
            setPadding(0, dp(8), 0, dp(8))
        }
        root.addView(statusText, matchWidth())

        val scrollView = ScrollView(this)
        rows = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
        }
        scrollView.addView(rows)
        root.addView(
            scrollView,
            LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f),
        )
    }

    private fun authorize() {
        signInButton.isEnabled = false
        statusText.text = "Requesting read-only Workspace directory access..."
        val request = AuthorizationRequest.builder()
            .setRequestedScopes(
                listOf(
                    Scope("https://www.googleapis.com/auth/admin.directory.user.readonly"),
                    Scope("https://www.googleapis.com/auth/admin.directory.orgunit.readonly"),
                ),
            )
            .build()

        Identity.getAuthorizationClient(this)
            .authorize(request)
            .addOnSuccessListener { result ->
                if (result.hasResolution()) {
                    val pendingIntent = result.pendingIntent
                    if (pendingIntent == null) {
                        signInButton.isEnabled = true
                        showError("Google requested authorization but provided no confirmation screen.")
                    } else try {
                        startIntentSenderForResult(
                            pendingIntent.intentSender,
                            AUTHORIZATION_REQUEST,
                            null,
                            0,
                            0,
                            0,
                        )
                    } catch (error: IntentSender.SendIntentException) {
                        signInButton.isEnabled = true
                        showError("Could not open Google authorization: ${error.message}")
                    }
                } else {
                    val token = result.accessToken
                    signInButton.isEnabled = true
                    if (token.isNullOrBlank()) {
                        showError("Google did not return an access token. Try again.")
                    } else {
                        accessToken = token
                        resetAndLoad()
                    }
                }
            }
            .addOnFailureListener { error ->
                signInButton.isEnabled = true
                showError("Google authorization failed: ${error.message ?: "unknown error"}")
            }
    }

    private fun selectTab(tab: Tab) {
        if (selectedTab == tab) return
        selectedTab = tab
        searchField.text.clear()
        render()
        if (accessToken != null) resetAndLoad()
    }

    private fun resetAndLoad() {
        when (selectedTab) {
            Tab.USERS -> {
                users.clear()
                userPageToken = null
            }
            Tab.ORG_UNITS -> {
                organizationalUnits.clear()
                orgUnitPageToken = null
            }
        }
        render()
        loadNextPage()
    }

    private fun loadNextPage() {
        val token = accessToken
        if (token == null) {
            authorize()
            return
        }
        if (loading) return
        loading = true
        render()
        val tab = selectedTab
        val pageToken = when (tab) {
            Tab.USERS -> userPageToken
            Tab.ORG_UNITS -> orgUnitPageToken
        }
        worker.execute {
            try {
                when (tab) {
                    Tab.USERS -> {
                        val page = api.users(token, pageToken)
                        mainHandler.post {
                            users.addAll(page.items)
                            userPageToken = page.nextPageToken
                            loading = false
                            render()
                        }
                    }
                    Tab.ORG_UNITS -> {
                        val page = api.organizationalUnits(token)
                        mainHandler.post {
                            organizationalUnits.addAll(page.items)
                            orgUnitPageToken = page.nextPageToken
                            loading = false
                            render()
                        }
                    }
                }
            } catch (error: Exception) {
                mainHandler.post {
                    loading = false
                    if (error is DirectoryApiException && error.statusCode == 401) {
                        accessToken = null
                        render()
                        showError("Authorization expired. Connect your Workspace account again.")
                    } else {
                        render()
                        showError(error.message ?: "Could not load directory data.")
                    }
                }
            }
        }
    }

    private fun render() {
        val connected = accessToken != null
        signInButton.visibility = if (connected) View.GONE else View.VISIBLE
        usersTab.isEnabled = !loading
        orgUnitsTab.isEnabled = !loading
        refreshButton.isEnabled = connected && !loading
        searchField.visibility = if (connected) View.VISIBLE else View.GONE

        val hasMore = when (selectedTab) {
            Tab.USERS -> userPageToken != null
            Tab.ORG_UNITS -> orgUnitPageToken != null
        }
        loadMoreButton.visibility = if (connected && hasMore) View.VISIBLE else View.GONE
        loadMoreButton.isEnabled = !loading

        statusText.text = when {
            loading -> "Loading ${selectedTab.label.lowercase()}..."
            !connected -> "Sign in with a Workspace administrator account to browse directory data."
            else -> when (selectedTab) {
                Tab.USERS -> "${users.size} users loaded"
                Tab.ORG_UNITS -> "${organizationalUnits.size} organizational units loaded"
            }
        }
        renderRows()
    }

    private fun renderRows() {
        if (!::rows.isInitialized) return
        rows.removeAllViews()
        val query = searchField.text?.toString()?.trim().orEmpty()
        val visibleRows = when (selectedTab) {
            Tab.USERS -> users.filter {
                query.isBlank() || listOf(it.name, it.email, it.organizationalUnit)
                    .any { value -> value.contains(query, ignoreCase = true) }
            }.map { user ->
                "${user.name}\n${user.email}\n${user.organizationalUnit}" +
                    if (user.suspended) "\nSuspended" else ""
            }
            Tab.ORG_UNITS -> organizationalUnits.filter {
                query.isBlank() || it.name.contains(query, ignoreCase = true) ||
                    it.path.contains(query, ignoreCase = true)
            }.map { "${it.name}\n${it.path}" }
        }
        if (visibleRows.isEmpty() && accessToken != null && !loading) {
            rows.addView(TextView(this).apply {
                text = if (query.isBlank()) "No results on this page." else "No loaded results match."
                textSize = 15f
                setPadding(0, dp(12), 0, dp(12))
            })
        }
        visibleRows.forEach { text ->
            rows.addView(TextView(this).apply {
                this.text = text
                textSize = 15f
                setTextColor(0xFF182230.toInt())
                setPadding(dp(12), dp(12), dp(12), dp(12))
                setBackgroundColor(0xFFF2F4F7.toInt())
            }, matchWidth().apply {
                bottomMargin = dp(8)
            })
        }
    }

    private fun showError(message: String) {
        statusText.text = message
        Toast.makeText(this, message, Toast.LENGTH_LONG).show()
    }

    private fun matchWidth() =
        LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT)

    private fun dp(value: Int): Int = (value * resources.displayMetrics.density).toInt()

    private enum class Tab(val label: String) {
        USERS("Users"),
        ORG_UNITS("Organizational units"),
    }

    companion object {
        private const val AUTHORIZATION_REQUEST = 1001
    }
}
