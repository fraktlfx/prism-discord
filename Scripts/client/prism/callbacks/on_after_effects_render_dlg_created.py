from PrismUtils.Decorators import err_catcher_plugin as err_catcher
from qtpy.QtCore import Qt
from qtpy.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QGroupBox,
    QVBoxLayout,
    QLabel,
    QTextEdit,
    QWidget,
    QLayout,
)

from prism_discord.client.prism.api import API
from prism_discord.client.discord.api import get_guild_members


@err_catcher(__name__)
def onAfterEffectsRenderDlgCreated(core: object, dlg: QWidget):
    # Only build once
    if hasattr(dlg, "gb_discord"):
        return

    # ---- Groupbox shell ----
    dlg.gb_discord = QGroupBox("Discord")
    dlg.gb_discord.setCheckable(True)
    dlg.gb_discord.setChecked(False)
    dlg.gb_discord.setObjectName("gb_discord")
    dlg.gb_discord.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    dlg.lo_discord_group = QVBoxLayout(dlg.gb_discord)
    dlg.lo_discord_group.setContentsMargins(-1, 15, -1, -1)

    # ---- Insert into dialog (IMPORTANT) ----
    # Put it right above the button box if present, otherwise append
    if hasattr(dlg, "lo_main"):
        if hasattr(dlg, "bb_main"):
            idx = dlg.lo_main.indexOf(dlg.bb_main)
            if idx != -1:
                dlg.lo_main.insertWidget(idx, dlg.gb_discord)
            else:
                dlg.lo_main.addWidget(dlg.gb_discord)
        else:
            dlg.lo_main.addWidget(dlg.gb_discord)
    else:
        # last resort: do nothing / or raise
        return

    # Build contents lazily on toggle (optional)
    dlg.gb_discord.toggled.connect(lambda checked: _discord_toggle(core, dlg, checked))


@err_catcher(__name__)
def _discord_toggle(core: object, dlg: QWidget, checked: bool):
    if checked:
        if getattr(dlg, "_discord_built", False):
            return
        _build_discord_contents(core, dlg)
        dlg._discord_built = True
    else:
        # If you want to *remove* widgets when unchecked:
        _clear_layout(dlg.lo_discord_group)
        dlg._discord_built = False


@err_catcher(__name__)
def _build_discord_contents(core: object, dlg: QWidget):
    # Widgets
    dlg.cb_discordUserPool = QComboBox()
    dlg.cb_discordUserPool.setPlaceholderText("Select Artist")

    # Publish row
    row_pub = QHBoxLayout()
    row_pub.setContentsMargins(10, 5, 0, 0)
    dlg.l_discordPublish = QLabel("Publish to Discord:")
    dlg.chb_discordPublish = QCheckBox()
    dlg.chb_discordPublish.setLayoutDirection(Qt.RightToLeft)
    row_pub.addWidget(dlg.l_discordPublish)
    row_pub.addStretch()
    row_pub.addWidget(dlg.chb_discordPublish)

    # Notify row
    row_notify = QHBoxLayout()
    row_notify.setContentsMargins(10, 5, 0, 0)
    dlg.l_discordNotify = QLabel("Notify Artist:")
    dlg.chb_discordNotify = QCheckBox()
    dlg.chb_discordNotify.setLayoutDirection(Qt.RightToLeft)
    row_notify.addWidget(dlg.l_discordNotify)
    row_notify.addStretch()
    row_notify.addWidget(dlg.chb_discordNotify)
    row_notify.addWidget(dlg.cb_discordUserPool)

    _populate_user_pool(core, dlg)

    dlg.lo_discord_group.addLayout(row_pub)
    dlg.lo_discord_group.addLayout(row_notify)

    # Approvals row (conditional)
    if API(core).get_server_approvals() is True:
        row_appr = QHBoxLayout()
        row_appr.setContentsMargins(10, 5, 0, 0)
        dlg.l_approvals = QLabel("Status:")
        dlg.cb_approvals = QComboBox()
        dlg.cb_approvals.addItems(["Work in Progress", "Request Review"])
        row_appr.addWidget(dlg.l_approvals)
        row_appr.addWidget(dlg.cb_approvals)
        dlg.lo_discord_group.addLayout(row_appr)

    # Comments
    dlg.te_discordComments = QTextEdit()
    dlg.te_discordComments.setPlaceholderText("(Optional) Leave your Discord comments here")
    dlg.lo_discord_group.addWidget(dlg.te_discordComments)


def _clear_layout(layout: QLayout):
    """Safely deletes all items in a layout (widgets + nested layouts)."""
    while layout.count():
        item = layout.takeAt(0)
        w = item.widget()
        l = item.layout()
        if w is not None:
            w.setParent(None)
            w.deleteLater()
        elif l is not None:
            _clear_layout(l)
            l.deleteLater()


def _populate_user_pool(core: object, dlg: object):
    """
    Populate the Discord user pool dropdown in the AE Render Dialog.

    Args:
        core (object): The core application object.
        dlg (object): The AE Render Dialog object.
    """

    try:
        token = API(core).get_app_token()
        guild_members = get_guild_members(token=token, guild_id=API(core).get_current_guild_id())
        print(f"Retrieved guild members: {guild_members}")

        users = []
        for member in guild_members:
            users.append(member["name"])

        dlg.cb_discordUserPool.addItems(users)

    except Exception as e:
        print(f"Failed to populate user pool: {e}")
