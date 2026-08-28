import os
import webbrowser
from pathlib import Path

from prism_discord.client.prism.api import API
from PrismUtils.Decorators import err_catcher_plugin as err_catcher
from qtpy.QtCore import Qt
from qtpy.QtGui import QIcon, QPixmap
from qtpy.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QSpacerItem,
    QTabWidget,
    QAction,
    QVBoxLayout,
    QWidget,
)


class SettingsUI:
    def __init__(self, core):
        super().__init__()
        self.core = core

    @err_catcher(__name__)
    def create_discord_studio_settings_ui(self, origin, settings):
        if not hasattr(origin, "w_discordStudioTab"):
            origin.w_discordStudioTab = QWidget()
            lo_discord = QVBoxLayout(origin.w_discordStudioTab)
            lo_discord.setSpacing(15)
            lo_discord.addStretch()

            self._create_settings_tabs(lo_discord, origin)

            self._create_discord_tokens_settings_menu(lo_discord, origin)
            self._create_notifications_publish_settings_menu(lo_discord, origin)
            self._create_approvals_settings_menu(lo_discord, origin)
            self._create_server_settings_menu(lo_discord, origin)
            # self._create_license_settings_menu(lo_discord, origin)

            lo_discord.addStretch()

            self._create_links_section(lo_discord, origin)

            origin.addTab(origin.w_discordStudioTab, "Discord")

    # Create the Discord UI for the Project Settings
    @err_catcher(__name__)
    def create_discord_project_settings_ui(self, origin, settings):
        if not hasattr(origin, "w_discordProjectTab"):
            origin.w_discordProjectTab = QWidget()
            lo_discord = QVBoxLayout(origin.w_discordProjectTab)
            lo_discord.setSpacing(15)
            lo_discord.addStretch()

            self._create_settings_tabs(lo_discord, origin)

            self._create_discord_tokens_settings_menu(lo_discord, origin)
            self._create_notifications_publish_settings_menu(lo_discord, origin)
            self._create_custom_channel_settings(lo_discord, origin)
            self._create_approvals_settings_menu(lo_discord, origin)
            self._create_server_settings_menu(lo_discord, origin)
            # self._create_license_settings_menu(lo_discord, origin)

            lo_discord.addStretch()

            self._create_links_section(lo_discord, origin)

            origin.addTab(origin.w_discordProjectTab, "Discord")

    # Create the Custom Channel UI for Project tab
    @err_catcher(__name__)
    def create_discord_custom_channel_ui(self, origin, settings):
        if not hasattr(origin, "w_discordCustomChannelTab"):
            origin.w_discordCustomChannelTab = QWidget()
            lo_discord = QVBoxLayout(origin.w_discordCustomChannelTab)

            self._create_custom_channel_settings(lo_discord, origin)

            origin.addTab(origin.w_discordCustomChannelTab, "Discord")

    # Create the User Settings UI
    @err_catcher(__name__)
    def create_user_settings_ui(self, origin):
        if not hasattr(origin, "w_discordUserTab"):
            origin.w_discordUserTab = QWidget()
            lo_discordUserTab = QVBoxLayout(origin.w_discordUserTab)

            plugin_directory = Path(__file__).resolve().parents[4]
            discord_icon = os.path.join(plugin_directory, "Resources", "discord-mark-white.svg")

            b_discord_signin = QPushButton("Sign in with Discord")
            b_discord_signin.setIcon(QIcon(discord_icon))
            b_discord_signin.setIconSize(b_discord_signin.iconSize())

            # Discord Sign-in button ---------
            lo_signin = QHBoxLayout()
            b_discord_signin.setFixedHeight(44)
            b_discord_signin.setMinimumWidth(260)
            b_discord_signin.setCursor(Qt.PointingHandCursor)
            b_discord_signin.setStyleSheet(
                """
                QPushButton {
                    color: #ffffff;
                    background-color: #5865F2;
                    border: 0;
                    border-radius: 6px;
                    padding: 8px 16px;
                    font-family: "Lato", sans-serif;
                    font-size: 16px;
                    font-weight: 600;
                    text-align: center;
                }
                QPushButton:hover { background-color: #4752C4; }
                QPushButton:pressed { background-color: #3B40A4; }
                QPushButton:disabled {
                    background-color:  #5865F2;
                    color: #ffffff;
                    opacity: 0.6;
                }
            """
            )
            origin.b_discord_signin = b_discord_signin

            b_discord_signout = QPushButton()
            b_discord_signout.setStyleSheet(
                """
                QPushButton {
                    color: #DBB071;
                    background-color: #1A1818;
                    border: 0;
                    border-radius: 6px;
                    padding: 12px 8px;
                    font-family: "Lato", sans-serif;
                    font-size: 16px;
                    font-weight: 600;
                    text-align: center;
                }
                """
            )
            logout_icon = os.path.join(plugin_directory, "Resources", "log-out.svg")
            b_discord_signout.setIcon(QIcon(logout_icon))
            # b_discord_signout.setMinimumHeight(100)
            origin.b_discord_signout = b_discord_signout

            lo_signin.addStretch()
            lo_signin.addWidget(origin.b_discord_signin)
            lo_signin.addWidget(origin.b_discord_signout)
            lo_signin.addStretch()

            lo_sites = QHBoxLayout()
            l_prism_discord = self._grab_prism_discord_logo()
            l_fraktl = self._grab_fraktl_logo()
            lo_sites.addWidget(l_prism_discord)
            lo_sites.addStretch()
            lo_sites.addWidget(l_fraktl)

            spacer = QSpacerItem(10, 5, QSizePolicy.Expanding, QSizePolicy.Minimum)
            lo_discordUserTab.addStretch()
            # if API(self.core).get_client_id() != "" or API(self.core).get_client_secret() != "":
            #     discord_id = API(self.core).get_prism_discord_user_id()
            #     if discord_id is None:
            lo_discordUserTab.addLayout(lo_signin)
            lo_discordUserTab.addSpacerItem(spacer)

            lo_discordUserTab.addStretch()
            lo_discordUserTab.addLayout(lo_sites)

            origin.addTab(origin.w_discordUserTab, "Discord")

    def _create_settings_tabs(self, lo_discord, origin):
        discord_settings_tabs = QTabWidget()

        self.notification_settings_tab = QWidget()
        self.approvals_settings_tab = QWidget()
        self.server_settings_tab = QWidget()
        self.tokens_settings_tab = QWidget()
        self.license_settings_tab = QWidget()

        lo_discord.addWidget(discord_settings_tabs)
        discord_settings_tabs.addTab(self.notification_settings_tab, "Notifications")
        discord_settings_tabs.addTab(self.approvals_settings_tab, "Approvals")
        discord_settings_tabs.addTab(self.server_settings_tab, "Server")
        discord_settings_tabs.addTab(self.tokens_settings_tab, "Tokens")

        if API(self.core).is_studio_loaded() is None:
            self.custom_channel_settings_tab = QWidget()
            discord_settings_tabs.addTab(self.custom_channel_settings_tab, "Custom Channel")
        # discord_settings_tabs.addTab(self.license_settings_tab, "License")

    @err_catcher(__name__)
    # Create the Discord OAuth Token Settings Menu
    @err_catcher(__name__)
    def _create_discord_tokens_settings_menu(self, lo_discord, origin):
        lo_discord_token = QVBoxLayout()
        self.tokens_settings_tab.setLayout(lo_discord_token)

        # -------- BOT TOKEN ---------- #
        lo_discord_app_token = QHBoxLayout()

        l_discord_app_token = QLabel("App Token: ")
        origin.l_discord_app_token = l_discord_app_token

        le_discord_app_token = QLineEdit()
        le_discord_app_token.setPlaceholderText("Input App Token --->")
        le_discord_app_token.setEchoMode(QLineEdit.Password)
        le_discord_app_token.setReadOnly(True)
        le_discord_app_token.setFocusPolicy(Qt.NoFocus)
        le_discord_app_token.setContextMenuPolicy(Qt.NoContextMenu)
        origin.le_discord_app_token = le_discord_app_token

        b_discord_app_token = QPushButton("Input App Token")
        origin.b_discord_app_token = b_discord_app_token

        lo_discord_app_token.addWidget(origin.l_discord_app_token)
        lo_discord_app_token.addWidget(origin.le_discord_app_token, 1)
        lo_discord_app_token.addWidget(origin.b_discord_app_token, 0, Qt.AlignBottom)

        lo_discord_token.addLayout(lo_discord_app_token)

        # -------- CLIENT ID ---------- #
        lo_discord_client_id = QHBoxLayout()

        l_discord_client_id = QLabel("Client ID: ")
        origin.l_discord_client_id = l_discord_client_id

        le_discord_client_id = QLineEdit()
        le_discord_client_id.setPlaceholderText("Input Client ID --->")
        le_discord_client_id.setEchoMode(QLineEdit.Password)
        le_discord_client_id.setReadOnly(True)
        le_discord_client_id.setFocusPolicy(Qt.NoFocus)
        le_discord_client_id.setContextMenuPolicy(Qt.NoContextMenu)
        origin.le_discord_client_id = le_discord_client_id

        b_discord_client_id = QPushButton("Input Client ID")
        origin.b_discord_client_id = b_discord_client_id

        lo_discord_client_id.addWidget(origin.l_discord_client_id)
        lo_discord_client_id.addWidget(origin.le_discord_client_id, 1)
        lo_discord_client_id.addWidget(origin.b_discord_client_id, 0, Qt.AlignBottom)

        lo_discord_token.addLayout(lo_discord_client_id)

        # -------- CLIENT SECRET ---------- #
        lo_discord_client_secret = QHBoxLayout()

        l_discord_client_secret = QLabel("Client Secret: ")
        origin.l_discord_client_secret = l_discord_client_secret

        le_discord_client_secret = QLineEdit()
        le_discord_client_secret.setPlaceholderText("Input Client Secret --->")
        le_discord_client_secret.setEchoMode(QLineEdit.Password)
        le_discord_client_secret.setReadOnly(True)
        le_discord_client_secret.setFocusPolicy(Qt.NoFocus)
        le_discord_client_secret.setContextMenuPolicy(Qt.NoContextMenu)
        origin.le_discord_client_secret = le_discord_client_secret

        b_discord_client_secret = QPushButton("Input Client Secret")
        origin.b_discord_client_secret = b_discord_client_secret

        lo_discord_client_secret.addWidget(origin.l_discord_client_secret)
        lo_discord_client_secret.addWidget(origin.le_discord_client_secret, 1)
        lo_discord_client_secret.addWidget(origin.b_discord_client_secret, 0, Qt.AlignBottom)

        lo_discord_token.addLayout(lo_discord_client_secret)

        lo_discord_token.addStretch()

    @err_catcher(__name__)
    def _create_notifications_publish_settings_menu(self, lo_discord, origin):
        lo_discord_notifications = QVBoxLayout()
        self.notification_settings_tab.setLayout(lo_discord_notifications)

        lo_notifications = QVBoxLayout()
        lo_notifications.setContentsMargins(0, 30, 0, 0)

        # --- Notify Method --- #
        lo_notify_method = QHBoxLayout()
        l_notify_method = QLabel("Method:")
        cb_notify_method = QComboBox()
        origin.cb_notify_method = cb_notify_method

        l_notify_method_help = self._grab_help_icon()
        l_notify_method_help.setToolTip("""<p style='line-height:1;'>
                                        <span style='color:DodgerBlue;'><b>Direct</b></span>: Notify the selected user by Direct message<br>
                                        <br>
                                        <span style='color:Tomato;'><b>Channel</b></span>: Notify selected user in the Discord Channel
                                        </p>""")

        lo_notify_method.addWidget(l_notify_method)
        lo_notify_method.addWidget(origin.cb_notify_method)
        lo_notify_method.addWidget(l_notify_method_help)
        lo_notify_method.addStretch()

        # --- User Pool --- #
        lo_notify_user_pool = QHBoxLayout()
        l_notify_user_pool = QLabel("User Pool:")
        cb_notify_user_pool = QComboBox()
        l_notify_user_pool_help = self._grab_help_icon()
        l_notify_user_pool_help.setToolTip("""<p style='line-height:1;'>
                                        <span style='color:DodgerBlue;'><b>Discord</b></span>: Grab users from the Discord User pool<br>
                                        <br>
                                        <span style='color:Tomato;'><b>Prism Studio*</b></span>: Grab users from the Prism Studio User pool<br>
                                        <br>
                                        <i>* This option is not currently available. Will implement in the future.</i>
                                        </p>""")
        origin.cb_notify_user_pool = cb_notify_user_pool

        lo_notify_user_pool.addWidget(l_notify_user_pool)
        lo_notify_user_pool.addWidget(origin.cb_notify_user_pool)
        lo_notify_user_pool.addWidget(l_notify_user_pool_help)
        lo_notify_user_pool.addStretch()

        lo_notifications.addLayout(lo_notify_method)
        lo_notifications.addLayout(lo_notify_user_pool)

        lo_discord_notifications.addLayout(lo_notifications)
        lo_discord_notifications.setAlignment(lo_notifications, Qt.AlignTop)

    # Create Custom Channel Settings
    @err_catcher(__name__)
    def _create_custom_channel_settings(self, lo_discord, origin):
        plugin_directory = Path(__file__).resolve().parents[4]

        lo_custom_channel = QHBoxLayout()

        origin.l_custom_channel = QLabel("Channel Name: ")
        origin.le_custom_channel = QLineEdit()
        origin.le_custom_channel.setPlaceholderText("Enter the custom channel name")
        origin.le_custom_channel_action = QAction(
            origin.le_custom_channel,
            icon=QIcon(os.path.join(plugin_directory, "Resources", "not_verified.png")),
        )
        origin.le_custom_channel_action.setToolTip("Verification Status")
        origin.le_custom_channel.addAction(
            origin.le_custom_channel_action, QLineEdit.TrailingPosition
        )

        origin.b_custom_channel_verify = QPushButton("Verify")

        origin.l_custom_channel_help = self._grab_help_icon()
        origin.l_custom_channel_help.setToolTip(
            """
                                        <span>Enter the name of the custom channel you want to send notifications/publishes.</span>
            """
        )

        lo_custom_channel.addWidget(origin.l_custom_channel)
        lo_custom_channel.addWidget(origin.le_custom_channel)
        lo_custom_channel.addWidget(origin.b_custom_channel_verify)
        lo_custom_channel.addWidget(origin.l_custom_channel_help)
        lo_custom_channel.addStretch()

        if API(self.core).is_studio_loaded() is not None:
            gb_custom_channel = QGroupBox()
            gb_custom_channel.setTitle("Custom Channel")
            gb_custom_channel.setLayout(lo_custom_channel)
            lo_discord.addWidget(gb_custom_channel)
        else:
            # Add to custom channel settings tab (only exists when Studio plugin isn't loaded)
            if hasattr(self, "custom_channel_settings_tab"):
                self.custom_channel_settings_tab.setLayout(lo_custom_channel)

    # Create Approvals Settings Menu
    @err_catcher(name=__name__)
    def _create_approvals_settings_menu(self, lo_discord, origin):
        plugin_directory = Path(__file__).resolve().parents[4]

        # --- Root Layout --- #
        lo_discord_approvals = QVBoxLayout()
        self.approvals_settings_tab.setLayout(lo_discord_approvals)
        lo_discord_approvals.setSpacing(10)
        lo_discord_approvals.setContentsMargins(12, 12, 12, 12)

        # --- Enable Approvals --- #
        lo_approvals_toggle = QHBoxLayout()
        l_approvals = QLabel("Enable: ")
        origin.chb_approvals = QCheckBox()
        origin.chb_approvals.setChecked(False)

        lo_approvals_toggle.addWidget(l_approvals)
        lo_approvals_toggle.addWidget(origin.chb_approvals)
        lo_approvals_toggle.addStretch()

        # --- Update Status Toggle --- #
        lo_update_status_toggle = QHBoxLayout()
        l_update_status = QLabel("Update Status: ")
        origin.chb_approvals_update_status = QCheckBox()
        origin.chb_approvals_update_status.setChecked(False)

        lo_update_status_toggle.addWidget(l_update_status)
        lo_update_status_toggle.addWidget(origin.chb_approvals_update_status)
        lo_update_status_toggle.addStretch()

        # --- Enable Roles --- #
        lo_role_status = QHBoxLayout()
        l_role_status = QLabel("Enable Roles: ")
        origin.chb_role_status = QCheckBox()
        origin.chb_role_status.setChecked(False)

        lo_role_status.addWidget(l_role_status)
        lo_role_status.addWidget(origin.chb_role_status)
        lo_role_status.addStretch()

        # --- Role Input --- #
        lo_approvals_role = QHBoxLayout()
        l_approvals_role = QLabel("Role: ")
        origin.le_approvals_role = QLineEdit()
        origin.le_approvals_role.setPlaceholderText("Enter Approvals Role")
        origin.le_approvals_role_action = QAction(
            origin.le_approvals_role,
            icon=QIcon(os.path.join(plugin_directory, "Resources", "not_verified.png")),
        )
        origin.le_approvals_role.addAction(
            origin.le_approvals_role_action, QLineEdit.TrailingPosition
        )

        origin.b_approvals_role = QPushButton("Verify")

        lo_approvals_role.addWidget(l_approvals_role)
        lo_approvals_role.addWidget(origin.le_approvals_role)
        lo_approvals_role.addWidget(origin.b_approvals_role)
        lo_approvals_role.addStretch()

        # --- Assemble --- #
        lo_discord_approvals.addLayout(lo_approvals_toggle)
        lo_discord_approvals.addLayout(lo_update_status_toggle)
        lo_discord_approvals.addLayout(lo_role_status)
        lo_discord_approvals.addLayout(lo_approvals_role)
        lo_discord_approvals.addStretch()

    @err_catcher(__name__)
    def _create_server_settings_menu(self, lo_discord, origin):
        plugin_directory = Path(__file__).resolve().parents[4]

        lo_discord_server = QVBoxLayout()
        self.server_settings_tab.setLayout(lo_discord_server)

        gb_server = QGroupBox()
        gb_server.setContentsMargins(0, 30, 0, 0)
        lo_server = QVBoxLayout()
        gb_server.setLayout(lo_server)

        lo_status = QHBoxLayout()
        l_server_status = QLabel("Status:")
        l_server_status_value = QLabel("Offline")
        fo_server_status_value = l_server_status_value.font()
        fo_server_status_value.setItalic(True)
        l_server_status_value.setFont(fo_server_status_value)
        origin.l_server_status_value = l_server_status_value

        lo_status.addWidget(l_server_status)
        lo_status.addWidget(origin.l_server_status_value)
        lo_status.addStretch()

        origin.b_server = QPushButton("Start Server")
        origin.b_reset_server = QPushButton("Reset Server")

        lo_status.addWidget(origin.b_server)
        lo_status.addWidget(origin.b_reset_server)

        lo_machine = QHBoxLayout()
        lo_machine.setSpacing(6)

        l_machine = QLabel("Machine:")
        l_machine_value = QLabel("---------")
        f_machine = l_machine_value.font()
        f_machine.setItalic(True)
        l_machine_value.setFont(f_machine)
        origin.l_machine_value = l_machine_value

        lo_machine.addWidget(l_machine)
        lo_machine.addWidget(origin.l_machine_value)
        lo_machine.addStretch()

        lo_discord_server_name = QHBoxLayout()
        l_discord_server_name = QLabel("Guild Name:")
        origin.le_discord_server_name = QLineEdit()
        origin.le_discord_server_name.setPlaceholderText("Enter your Discord Guild Name")
        origin.le_discord_server_name_action = QAction(
            origin.le_discord_server_name,
            icon=QIcon(os.path.join(plugin_directory, "Resources", "not_verified.png")),
        )
        origin.le_discord_server_name.addAction(
            origin.le_discord_server_name_action, QLineEdit.TrailingPosition
        )

        origin.b_discord_server_verify = QPushButton("Verify")

        l_discord_server_help = self._grab_help_icon()
        l_discord_server_help.setToolTip("""<p style='line-height:1;'>
                                Enter your Discord Guild Name<br><br>
                                Note: Because the app can theoretically be installed on multiple guilds, you need to specify which server you are trying to connect to.
                                </p>""")
        lo_discord_server_name.addWidget(l_discord_server_name)
        lo_discord_server_name.addWidget(origin.le_discord_server_name)
        lo_discord_server_name.addWidget(origin.b_discord_server_verify)
        lo_discord_server_name.addWidget(l_discord_server_help)

        lo_server.addLayout(lo_status)
        lo_server.addLayout(lo_machine)
        lo_server.addLayout(lo_discord_server_name)

        lo_discord_server.addWidget(gb_server)
        lo_discord_server.setAlignment(gb_server, Qt.AlignTop)
        lo_discord_server.addStretch()

    def _create_links_section(self, lo_discord, origin):
        lo_links = QHBoxLayout()
        l_prism_discord_logo = self._grab_prism_discord_logo()
        l_fraktl_logo = self._grab_fraktl_logo()

        lo_links.addWidget(l_prism_discord_logo)
        lo_links.addStretch()
        lo_links.addWidget(l_fraktl_logo)

        lo_discord.addLayout(lo_links)

    @err_catcher(__name__)
    def _grab_discord_logo(self):
        l_discord = QLabel()

        plugin_directory = Path(__file__).resolve().parents[4]
        i_discord = os.path.join(plugin_directory, "Resources", "discord-logo-blue.svg")

        pixmap = QPixmap(i_discord)

        scale = 0.5
        l_discord.setPixmap(pixmap)
        l_discord.setScaledContents(True)
        l_discord.setFixedSize(pixmap.width() * scale, pixmap.height() * scale)

        return l_discord

    @err_catcher(__name__)
    def _grab_help_icon(self):
        l_help = QLabel()
        help_icon = os.path.join(self.core.prismLibs, "Scripts", "UserInterfacesPrism", "help.png")

        pixmap = QPixmap(help_icon)

        l_help.setPixmap(pixmap)

        return l_help

    @err_catcher(__name__)
    def _grab_prism_discord_logo(self):
        l_prism_discord = QLabel()

        plugin_directory = Path(__file__).resolve().parents[4]
        i_fraktl = os.path.join(plugin_directory, "Resources", "prism_discord_logo_banner.png")

        pixmap = QPixmap(i_fraktl)

        scale = 0.125
        l_prism_discord.setPixmap(pixmap)
        l_prism_discord.setScaledContents(True)
        l_prism_discord.setFixedSize(pixmap.width() * scale, pixmap.height() * scale)
        l_prism_discord.setCursor(Qt.CursorShape.PointingHandCursor)
        l_prism_discord.mousePressEvent = lambda e: webbrowser.open(
            "https://docs.fraktlfx.com/prism/discord/home"
        )

        return l_prism_discord

    @err_catcher(__name__)
    def _grab_logout_icon(self):
        l_logout = QLabel()

        plugin_directory = Path(__file__).resolve().parents[4]
        i_logout = os.path.join(plugin_directory, "Resources", "log-out.svg")

        pixmap = QPixmap(i_logout)

        # Set pixmap to label and scale
        scale = 0.015
        l_logout.setPixmap(pixmap)
        l_logout.setScaledContents(True)
        l_logout.setFixedSize(pixmap.width() * scale, pixmap.height() * scale)
        l_logout.setContentsMargins(0, 0, 0, 0)

        return l_logout

    @err_catcher(__name__)
    def _grab_fraktl_logo(self):
        l_fraktl = QLabel()

        plugin_directory = Path(__file__).resolve().parents[4]
        i_fraktl = os.path.join(plugin_directory, "Resources", "fraktl-logo.svg")

        pixmap = QPixmap(i_fraktl)

        scale = 0.05
        l_fraktl.setPixmap(pixmap)
        l_fraktl.setScaledContents(True)
        l_fraktl.setFixedSize(pixmap.width() * scale, pixmap.height() * scale)
        l_fraktl.setCursor(Qt.CursorShape.PointingHandCursor)
        l_fraktl.mousePressEvent = lambda e: webbrowser.open("https://fraktlfx.com")

        return l_fraktl

    # Grab verify icon
    def _grab_verify_icon(self):
        l_verify = QLabel()
        # plugin_directory = Path(__file__).resolve().parents[4]
        # i_verify = os.path.join(plugin_directory, "Resources", "not_verified.png")

        pixmap = QPixmap(l_verify)

        l_verify.setPixmap(pixmap)

        return l_verify

    @err_catcher(__name__)
    def _grab_prism_discord_logo(self):
        l_prism_discord = QLabel()

        plugin_directory = Path(__file__).resolve().parents[4]
        i_fraktl = os.path.join(
            plugin_directory, "Resources", "prism_discord_logo_studio_banner.png"
        )

        pixmap = QPixmap(i_fraktl)

        scale = 0.125
        l_prism_discord.setPixmap(pixmap)
        l_prism_discord.setScaledContents(True)
        l_prism_discord.setFixedSize(pixmap.width() * scale, pixmap.height() * scale)
        l_prism_discord.setCursor(Qt.CursorShape.PointingHandCursor)
        l_prism_discord.mousePressEvent = lambda e: webbrowser.open(
            "https://docs.fraktlfx.com/prism/discord/home"
        )

        return l_prism_discord
