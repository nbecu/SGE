import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from mainClasses.SGSGE import *

monApp=QtWidgets.QApplication([])

myModel=SGModel(700,600, windowTitle="Advanced rule-based symbology - Position + Attributes")

Cell = myModel.newCellsOnGrid(10, 10, "square", size=50)
Cell.setEntities("landUse", "grass")
Cell.setEntities_withColumn("landUse", "forest", 1)
Cell.setEntities_withColumn("landUse", "forest", 2)
Cell.setRandomEntities("landUse", "shrub", 10)

# Add protection level attribute
Cell.setEntities("ProtectionLevel", "Free")
Cell.setRandomEntities("ProtectionLevel", "Reserve", 1)

# ============================================================================
# Background symbology: Land use colors
# ============================================================================
Cell.newSymbology("landUse",
    {
        "grass": Qt.green,
        "shrub": Qt.yellow,
        "forest": Qt.darkGreen
    },
    name="LandUse_Background"
)

# ============================================================================
# Advanced rule-based symbology: Access cell position AND attributes
# ============================================================================
# This rule demonstrates accessing:
# 1. Cell attributes (landUse, ProtectionLevel)
# 2. Cell position (x, y coordinates)
# 3. Properties like number of agents on cell

def advanced_multi_context_rule(cell):
    """
    Advanced rule that combines:
    - Multiple attributes (landUse, ProtectionLevel)
    - Position information (x, y coordinates)
    - Cell context (agents count, etc.)

    Result: Different styles based on position AND attributes
    """
    land_use = cell.getValue("landUse")
    protection = cell.getValue("ProtectionLevel")

    # Access cell position
    x, y = cell.xCoord, cell.yCoord

    # Access cell context
    agent_count = len(cell.agents) if hasattr(cell, 'agents') else 0

    # Corner cells (x=1 or x=10 or y=1 or y=10) with Reserve status
    is_corner = (x == 1 or x == 10 or y == 1 or y == 10)
    is_reserve = (protection == "Reserve")

    # === CASE 1: Corner reserves → thicker borders
    if is_corner and is_reserve:
        return SGAspect(
            border_color=Qt.red,
            border_size=6,
            text_content="Corner Reserve",
            text_color=Qt.white
        )

    # === CASE 2: Forest reserve (any position) → magenta
    elif land_use == "forest" and is_reserve:
        return SGAspect(
            border_color=Qt.magenta,
            border_size=4,
            text_content="Forest Reserve"
        )

    # === CASE 3: Shrub reserve → orange
    elif land_use == "shrub" and is_reserve:
        return SGAspect(
            border_color=Qt.darkyellow,
            border_size=3,
            text_content="Shrub Res"
        )

    # === CASE 4: Free cells with agents → blue border
    elif agent_count > 0:
        return SGAspect(
            border_color=Qt.blue,
            border_size=2,
            text_content=f"Agent: {agent_count}"
        )

    # === DEFAULT: Free cells → thin gray
    else:
        return SGAspect(border_color=Qt.gray, border_size=1)

Cell.newSymbologyRule("ProtectionLevel", advanced_multi_context_rule,
                      name="AdvancedMultiContext")

# Optional: Create some agents to demonstrate agent-based styling
agent_type = myModel.newAgentType("Scout", defaultColor=Qt.blue,shape="ellipseAgent1")
agent_type.newAgentOnCell(Cell.getCell(3, 3))
agent_type.newAgentOnCell(Cell.getCell(5, 5))
agent_type.newAgentOnCell(Cell.getCell(7, 2))

myModel.launch()

sys.exit(monApp.exec())
