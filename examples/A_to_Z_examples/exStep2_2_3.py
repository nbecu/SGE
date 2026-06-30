import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from mainClasses.SGSGE import *

monApp=QtWidgets.QApplication([])

myModel=SGModel(700,600, windowTitle="Extended Symbology - Combine multiple attributes")

Cell = myModel.newCellsOnGrid(10, 10, "square", size=50)
Cell.setEntities("landUse", "grass")
Cell.setEntities_withColumn("landUse", "forest", 1)
Cell.setEntities_withColumn("landUse", "forest", 2)
Cell.setRandomEntities("landUse", "shrub", 10)

Cell.setEntities("ProtectionLevel", "Free")
Cell.setRandomEntities("ProtectionLevel", "Reserve", 1)

# ============================================================================
# Extended Symbology: Combine multiple attributes in a hierarchy
# ============================================================================
# newSymbologyExtended() creates a hierarchical symbology that combines
# multiple attributes. Each attribute level extends the previous one.
#
# Example: landUse colors (background) + ProtectionLevel styling (border)

Cell.newSymbologyExtended([
    "landUse", {
        "grass": Qt.green,
        "shrub": Qt.yellow,
        "forest": Qt.darkGreen
    },
    "ProtectionLevel", {
        "Reserve": SGAspect(border_color=Qt.magenta, border_size=3),
        "Free": SGAspect(border_color=Qt.gray, border_size=1)
    }
], name="LandUse_Protected_Magenta")

# Alternative: different protection styling (red instead of magenta)
Cell.newSymbologyExtended([
    "landUse", {
        "grass": Qt.green,
        "shrub": Qt.yellow,
        "forest": Qt.darkGreen
    },
    "ProtectionLevel", {
        "Reserve": SGAspect(border_color=Qt.darkRed, border_size=5),
        "Free": SGAspect(border_color=Qt.black, border_size=1)
    }
], name="LandUse_Protected_Red", visible_in_menu=False)

# Display the main symbology
Cell.displaySymbology("LandUse_Protected_Magenta")

myModel.launch()

sys.exit(monApp.exec())
