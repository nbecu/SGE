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
print("=== LEVEL 0: Creating base symbology ===")
land_sym = Cell.newSymbology("landUse", {
    "grass": Qt.green,
    "shrub": Qt.yellow,
    "forest": Qt.darkGreen
}, name="LandUse_Base", visible_in_menu=True)

print(f"Created: {land_sym.name}")
print(f"  - visible_in_menu: {land_sym.visible_in_menu}")
print(f"  - parent: {land_sym.parent_symbology}")

# ============================================================================
# LEVEL 1: Extend base with protection level styling (magenta borders)
# ============================================================================
print("\n=== LEVEL 1: Extending with ProtectionLevel ===")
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

print(f"Created: {prot_magenta.name}")
print(f"  - visible_in_menu: {prot_magenta.visible_in_menu}")
print(f"  - parent: {prot_magenta.parent_symbology.name if prot_magenta.parent_symbology else None}")

# Alternative path: extend base with red borders
print("\n=== LEVEL 1 (parallel branch): Extending with RED borders ===")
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

print(f"Created: {prot_red.name}")
print(f"  - parent: {prot_red.parent_symbology.name if prot_red.parent_symbology else None}")

# ============================================================================
# LEVEL 2: Further extend the magenta branch with accessibility
# ============================================================================
print("\n=== LEVEL 2: Further extending magenta branch with Accessibility ===")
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

print(f"Created: {prot_magenta_access.name}")
print(f"  - visible_in_menu: {prot_magenta_access.visible_in_menu} (hidden from menu)")
print(f"  - parent: {prot_magenta_access.parent_symbology.name if prot_magenta_access.parent_symbology else None}")

# ============================================================================
# Visualize the hierarchy
# ============================================================================
print("\n" + "="*70)
print("HIERARCHY STRUCTURE:")
print("="*70)
print("""
LEVEL 0 (Root):
└─ LandUse_Base
   └─ background_color: {grass→green, shrub→yellow, forest→darkGreen}

LEVEL 1 (Parallel branches):
├─ LandUse_Protected_Magenta
│  └─ inherits: LandUse_Base colors
│  └─ adds: border_color {Reserve→magenta, Free→gray}
│
└─ LandUse_Protected_Red
   └─ inherits: LandUse_Base colors
   └─ adds: border_color {Reserve→red, Free→black}

LEVEL 2 (Deep branch):
└─ LandUse_Protected_Magenta_Accessible
   └─ inherits: LandUse_Base colors + LandUse_Protected_Magenta borders
   └─ adds: opacity + text_content based on Accessibility
   └─ HIDDEN from menu (internal construction)
""")

# ============================================================================
# Display options
# ============================================================================
print("="*70)
print("VISIBLE IN MENU (user can switch between):")
print("="*70)
print("- LandUse_Base")
print("- LandUse_Protected_Magenta")
print("- LandUse_Protected_Red")
print()
print("HIDDEN FROM MENU (internal construction):")
print("- LandUse_Protected_Magenta_Accessible")

print("\n✅ Example setup complete! Run in SGE to see the symbology hierarchy in action.")

myModel.launch()

sys.exit(monApp.exec())
