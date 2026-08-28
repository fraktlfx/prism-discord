from prism_discord.client.prism.api import API
from qtpy.QtCore import Qt
from qtpy.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QTextEdit,
    QWidget,
)
from PrismUtils.Decorators import err_catcher_plugin as err_catcher


class StateManagerUI:
    def __init__(self, core):
        self.core = core

    # Create the Discord section of the State Manager UI
    @err_catcher(__name__)
    def createStateManagerDiscordUI(self, state):
        state.cb_discordUserPool = QComboBox()
        state.cb_discordUserPool.setPlaceholderText("Select Artist")

        lo_discord_publish = QHBoxLayout()
        lo_discord_publish.setContentsMargins(10, 5, 0, 0)

        state.l_discordPublish = QLabel("Publish to Discord:")
        state.chb_discordPublish = QCheckBox()
        state.chb_discordPublish.setLayoutDirection(Qt.RightToLeft)

        lo_discord_notify = QHBoxLayout()
        lo_discord_notify.setContentsMargins(10, 5, 0, 0)

        state.l_discordNotify = QLabel("Notify Artist:")
        state.chb_discordNotify = QCheckBox()
        state.chb_discordNotify.setLayoutDirection(Qt.RightToLeft)

        if state.className != "Export" and state.className != "USD Export":
            lo_discord_publish.addWidget(state.l_discordPublish)
            lo_discord_publish.addWidget(state.chb_discordPublish)

        lo_discord_notify.addWidget(state.l_discordNotify)
        lo_discord_notify.addWidget(state.chb_discordNotify)
        lo_discord_notify.addWidget(state.cb_discordUserPool)

        lo_discord_approvals = QHBoxLayout()
        lo_discord_approvals.setContentsMargins(10, 5, 0, 0)
        state.l_approvals = QLabel("Status:")
        state.cb_approvals = QComboBox()
        state.cb_approvals.addItems(["Work in Progress", "Request Review"])

        if state.className != "Export" and state.className != "USD Export":
            lo_discord_approvals.addWidget(state.l_approvals)
            lo_discord_approvals.addWidget(state.cb_approvals)

        state.lo_discord_publish = lo_discord_publish
        state.lo_discord_notify = lo_discord_notify
        state.lo_discord_approvals = lo_discord_approvals

        if state.className != "Export":
            state.gb_discord.layout().addLayout(lo_discord_publish)
        state.gb_discord.layout().addLayout(lo_discord_notify)

        if API(self.core).get_server_approvals() is True:
            state.gb_discord.layout().addLayout(lo_discord_approvals)

        lo_comments = QHBoxLayout()
        lo_comments.setContentsMargins(10, 5, 0, 0)

        if state.className != "Export" and state.className != "USD Export":
            state.te_discordComments = QTextEdit()
            state.te_discordComments.setPlaceholderText(
                "(Optional) Leave your Discord comments here"
            )
            lo_comments.addWidget(state.te_discordComments)

        state.gb_discord.layout().addLayout(lo_comments)

    # Remove the Discord section of the State Manager UI
    @err_catcher(__name__)
    def removeCleanupLayout(self, layout, attribute_name, state):
        if hasattr(state, attribute_name):
            sub_layout = getattr(state, attribute_name)
            if sub_layout:
                for i in reversed(range(sub_layout.count())):
                    item = sub_layout.itemAt(i)
                    if item.widget():
                        widget = item.widget()
                        sub_layout.removeWidget(widget)
                        widget.deleteLater()
                    elif item.layout():
                        sub_layout.removeItem(item)
                        item.deleteLater()

                layout.removeItem(sub_layout)
                sub_layout.deleteLater()

                delattr(state, attribute_name)

            for attr in [
                "chb_discordPublish",
                "l_discordPublish",
                "cb_discordUserPool",
                "l_discordNotify",
                "chb_discordNotify",
                "l_approvals",
                "cb_approvals",
                "te_discordComments",
            ]:
                if hasattr(state, attr):
                    widget = getattr(state, attr)
                    if isinstance(widget, QWidget):
                        widget.deleteLater()
                    delattr(state, attr)
