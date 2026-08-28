from qtpy.QtCore import *
from qtpy.QtGui import *
from qtpy.QtWidgets import *


# Create a dialog to let the user know whether or not the upload was successful
class SuccessfulPOST:
    def __init__(self, uploaded, method):
        if uploaded == True and method == "Media":
            QMessageBox.information(
                None, "Discord Upload", "Asset has been uploaded successfully"
            )
        elif uploaded == False:
            QMessageBox.warning(None, "Discord Upload", "Failed to upload asset to Discord")
        else:
            None
