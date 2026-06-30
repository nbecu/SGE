import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from mainClasses.SGSGE import *

monApp=QtWidgets.QApplication([])

myModel=SGModel(700,600, windowTitle="Multiple symbologies - Background and border styling")

Cell = myModel.newCellsOnGrid(10, 10, "square", size=50)
Cell.setEntities("landUse", "grass")
Cell.setEntities_withColumn("landUse", "forest", 1)
Cell.setEntities_withColumn("landUse", "forest", 2)
Cell.setRandomEntities("landUse", "shrub", 10)

    
#adds a new attribute to the cells
Cell.setEntities("ProtectionLevel", "Free")
Cell.setRandomEntities("ProtectionLevel", "Reserve", 1)


# ============================================================================
# Create individual symbologies for different attributes
# ============================================================================

# Symbology 1: Land use colors (background colors for grass, shrub, forest)
Cell.newSymbology("landUse", {"grass":Qt.green,"shrub":Qt.yellow,"forest":Qt.darkGreen},
                  name="LandUse")

# Symbology 2: Protection level styling - first variant (magenta border for protected areas)
Cell.newSymbology("ProtectionLevel", {
    "Reserve": SGAspect(border_color=Qt.magenta, border_size=3),
    "Free": SGAspect(border_color=Qt.gray, border_size=1)
}, name="ProtectionLevel_Magenta")

# Symbology 3: Protection level styling - second variant (red border for protected areas)
Cell.newSymbology("ProtectionLevel", {
    "Reserve": SGAspect(border_color=Qt.darkRed, border_size=5),
    "Free": SGAspect(border_color=Qt.black, border_size=1)
}, name="ProtectionLevel_Red")

# ============================================================================
# Create symbology groups that combine multiple symbologies
# ============================================================================

# Group 1: Land use + Magenta protection styling
group1 = myModel.newSymbologyGroup(
    name="LandUse_WithMagentaProtection",
    symbology_names=["LandUse", "ProtectionLevel_Magenta"]
)

# Group 2: Land use + Red protection styling
group2 = myModel.newSymbologyGroup(
    name="LandUse_WithRedProtection",
    symbology_names=["LandUse", "ProtectionLevel_Red"]
)

# Activate the first group by default
group1.activate(myModel)

myModel.launch() 

sys.exit(monApp.exec())
