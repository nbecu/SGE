import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from mainClasses.SGSGE import *

monApp=QtWidgets.QApplication([])

myModel=SGModel(700,600, windowTitle="Rule-based symbology - Combining 2 attributes")

Cell = myModel.newCellsOnGrid(3, 3, "square", size=100)
Cell.setEntities("landUse", "grass")
Cell.setEntities_withColumn("landUse", "forest", 1)
Cell.setRandomEntities("landUse", "shrub", 3)

# Add protection level attribute
Cell.setEntities("ProtectionLevel", "Free")
Cell.setRandomEntities("ProtectionLevel", "Reserve", 3)

# ============================================================================
# Default symbology for landUse: colors (Level 0)
# ============================================================================
# This defines the default appearance for landUse values
# All other symbologies for this entity type will inherit these colors
Cell.setDefaultSymbology("landUse", {
    "grass": Qt.green,
    "shrub": Qt.yellow,
    "forest": Qt.darkGreen
})

# ============================================================================
# Rule-based symbology: Combine landUse + ProtectionLevel for border styling
# ============================================================================
# This rule creates DIFFERENT border styles based on BOTH attributes

def combined_attribute_rule(cell):
    """
    Rule that depends on TWO attributes simultaneously:
    - landUse (grass, shrub, forest)
    - ProtectionLevel (Free, Reserve)

    Different combinations → different border styles
    """
    land_use = cell.getValue("landUse")
    protection = cell.getValue("ProtectionLevel")

    # Forest + Reserve = thick magenta border (high priority)
    if land_use == "forest" and protection == "Reserve":
        return SGAspect(
            border_color=Qt.magenta, border_size=5,
            text_content="Protected Forest",
            text_color=Qt.white,  # Explicit white text for visibility
            text_size=10
        )

    # Shrub + Reserve = medium magenta border
    elif land_use == "shrub" and protection == "Reserve":
        return SGAspect(
            border_color=Qt.magenta, border_size=3,
            text_content="Protected Shrub",
            text_color=Qt.white,
            text_size=10
        )

    # Grass + Reserve = thin magenta border
    elif land_use == "grass" and protection == "Reserve":
        return SGAspect(
            border_color=Qt.magenta, border_size=2,
            text_content="Protected Grass",
            text_color=Qt.white,
            text_size=10
        )

    # Any Free cell = gray border (default)
    else:
        return SGAspect(border_color=Qt.gray, border_size=1)

Cell.newSymbologyRule("ProtectionLevel", combined_attribute_rule, name="LandUse_ProtectionCombined")

myModel.launch()

sys.exit(monApp.exec())
