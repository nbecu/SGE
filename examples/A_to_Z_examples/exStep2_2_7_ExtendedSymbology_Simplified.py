import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from mainClasses.SGSGE import *

monApp=QtWidgets.QApplication([])

myModel=SGModel(700,600, windowTitle="Simplified Extended Symbology - Cleaner syntax")

Cell = myModel.newCellsOnGrid(10, 10, "square", size=50)
Cell.setEntities("landUse", "grass")
Cell.setEntities_withColumn("landUse", "forest", 1)
Cell.setEntities_withColumn("landUse", "forest", 2)
Cell.setRandomEntities("landUse", "shrub", 10)

Cell.setEntities("ProtectionLevel", "Free")
Cell.setRandomEntities("ProtectionLevel", "Reserve", 1)

Cell.setEntities("Accessibility", "Easy")
Cell.setRandomEntities("Accessibility", "Hard", 2)

# ============================================================================
# SIMPLIFIED SYNTAX: Build symbology chain in one call
# ============================================================================
# Each tuple: (attribute, values_dict, name, visible_in_menu)
Cell.buildSymbologyChain([
    ("landUse", {
        "grass": Qt.green,
        "shrub": Qt.yellow,
        "forest": Qt.darkGreen
    }, "LandUse_Base", False),

    ("ProtectionLevel", {
        "Reserve": SGAspect(border_color=Qt.magenta, border_size=3),
        "Free": SGAspect(border_color=Qt.gray, border_size=1)
    }, "LandUse_Protected_Magenta", True),

    ("ProtectionLevel", {
        "Reserve": SGAspect(border_color=Qt.darkRed, border_size=5),
        "Free": SGAspect(border_color=Qt.black, border_size=1)
    }, "LandUse_Protected_Red", False),
])

# Second chain: extend from magenta with accessibility
Cell.buildSymbologyChain([
    ("Accessibility", {
        "Hard": SGAspect(opacity=0.6, text_content="♦ HARD"),
        "Easy": SGAspect(opacity=1.0, text_content="✓ EASY")
    }, "LandUse_Protected_Magenta_Accessible", False, parent_name="LandUse_Protected_Magenta")
])

# Display the main symbology
Cell.displaySymbology("LandUse_Protected_Magenta")

myModel.launch()

sys.exit(monApp.exec())
