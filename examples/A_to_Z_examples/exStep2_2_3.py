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


# Symbology allows to specify the visual representation (color, shape, etc.) of cells based on attribute values
# Symbology for land use colors (background)
Cell.newSymbology("landUse",{"grass":Qt.green,"shrub":Qt.yellow,"forest":Qt.darkGreen})

# First symbology for protection level: combines border color and width styling
Cell.newSymbology("ProtectionLevel", {
    "Reserve": SGAspect(border_color=Qt.magenta, border_size=3),
    "Free": SGAspect(border_color=Qt.gray, border_size=1)
}, name="ProtectionLevel_Style1")

# Second symbology for protection level: different border styling
Cell.newSymbology("ProtectionLevel", {
    "Reserve": SGAspect(border_color=Qt.darkRed, border_size=5),
    "Free": SGAspect(border_color=Qt.black, border_size=1)
}, name="ProtectionLevel_Style2")

# Display the second symbology style
Cell.displaySymbology("ProtectionLevel_Style2")

myModel.launch() 

sys.exit(monApp.exec())
