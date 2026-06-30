import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from mainClasses.SGSGE import *

monApp=QtWidgets.QApplication([])

myModel=SGModel(700,600, windowTitle="Extended Symbology Hierarchy - Building blocks of visualization")

Cell = myModel.newCellsOnGrid(10, 10, "square", size=50)
Cell.setEntities("landUse", "grass")
Cell.setEntities_withColumn("landUse", "forest", 1)
Cell.setEntities_withColumn("landUse", "forest", 2)
Cell.setRandomEntities("landUse", "shrub", 10)

# Add second attribute
Cell.setEntities("ProtectionLevel", "Free")
Cell.setRandomEntities("ProtectionLevel", "Reserve", 1)

# Add third attribute
Cell.setEntities("Accessibility", "Easy")
Cell.setRandomEntities("Accessibility", "Hard", 2)

# ============================================================================
# LEVEL 0: Base symbology (land use colors)
# ============================================================================
land_sym = Cell.newSymbology("landUse", {
    "grass": Qt.green,
    "shrub": Qt.yellow,
    "forest": Qt.darkGreen
}, name="LandUse_Base", visible_in_menu=True)

# ============================================================================
# LEVEL 1: Extend base with protection level styling (magenta borders)
# ============================================================================
prot_magenta = land_sym.extend(
    name="LandUse_Protected_Magenta",
    mapping={
        "Reserve": SGAspect(border_color=Qt.magenta, border_size=3),
        "Free": SGAspect(border_color=Qt.gray, border_size=1)
    },
    visible_in_menu=True
)
prot_magenta.rule_function = lambda cell: prot_magenta.resolve_aspect(
    entity=cell,
    attribute_value=cell.getValue("ProtectionLevel")
) if hasattr(cell, 'getValue') else None

# Alternative path: extend base with red borders
prot_red = land_sym.extend(
    name="LandUse_Protected_Red",
    mapping={
        "Reserve": SGAspect(border_color=Qt.darkRed, border_size=5),
        "Free": SGAspect(border_color=Qt.black, border_size=1)
    },
    visible_in_menu=True
)
prot_red.rule_function = lambda cell: prot_red.resolve_aspect(
    entity=cell,
    attribute_value=cell.getValue("ProtectionLevel")
) if hasattr(cell, 'getValue') else None

# ============================================================================
# LEVEL 2: Further extend the magenta branch with accessibility
# ============================================================================
prot_magenta_access = prot_magenta.extend(
    name="LandUse_Protected_Magenta_Accessible",
    mapping={
        "Hard": SGAspect(opacity=0.6, text_content="♦ HARD"),
        "Easy": SGAspect(opacity=1.0, text_content="✓ EASY")
    },
    visible_in_menu=False  # Hidden: this is an intermediate construction symbology
)
prot_magenta_access.rule_function = lambda cell: prot_magenta_access.resolve_aspect(
    entity=cell,
    attribute_value=cell.getValue("Accessibility")
) if hasattr(cell, 'getValue') else None


myModel.launch()

sys.exit(monApp.exec())
