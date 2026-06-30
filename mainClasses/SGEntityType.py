# Imports
from PyQt6.QtGui import *
from PyQt6.QtCore import *
from mainClasses.SGCell import SGCell
from mainClasses.SGAgent import SGAgent
from mainClasses.SGTile import SGTile
from mainClasses.SGEntity import SGEntity
from mainClasses.AttributeAndValueFunctionalities import *
from mainClasses.SGIndicator import SGIndicator
from mainClasses.SGModelAction import SGModelAction_OnEntities
from mainClasses.SGStack import SGStack
from mainClasses.SGExtensions import *
from mainClasses.SGAspectSystem import SGSymbology, SGSymbologyGroup, SGAspectResolver
from mainClasses.SGAspect import SGAspect
import numpy as np
from collections import Counter, defaultdict
import random
from typing import Union

# Definition of SGEntityType
class SGEntityType(AttributeAndValueFunctionalities):
    def __init__(self, sgModel, name, shape, defaultsize, entDefAttributesAndValues, defaultShapeColor):
        self.model = sgModel
        self.name = name
        self.dictAttributes = entDefAttributesAndValues if entDefAttributesAndValues is not None else {}
        self.attributesDefaultValues = {}
        self.shape = shape
        self.defaultsize = defaultsize
        self.defaultShapeColor = defaultShapeColor
        self.defaultBorderColor = Qt.black
        self.defaultBorderWidth = 1
        self.povShapeColor = {}
        self.povBorderColorAndWidth = {}
        self.shapeColorClassif = {}  # Classif will replace pov
        self.borderColorClassif = {}  # Classif will replace pov

        # Aspect system (hierarchical symbology management)
        self._auto_derived_symbologies = set()  # Track auto-derived names per EntityType (to catch duplicates)
        self._first_symbology_by_attribute = {}  # Track which attributes have had their first symbology auto-displayed
        self._default_symbology_by_attribute = {}  # {attribute: mapping or SGAspect} - inherited by all symbologies for that attribute

        # Create default symbology from default colors
        self.default_symbology = self._create_default_symbology()
        
        # Type identification attributes
        self.isAgentType = False
        self.isCellType = False
        self.isTileType = False
        self.isAGrid = False
        self.isEntity = False
        self.isEntityType = True
        
        #Define variables to handle the history 
        self.history={}
        self.history["value"]=defaultdict(list)
        self.watchers = {}
        self.IDincr = 0
        self.entities = []
        self.initAttributes(entDefAttributesAndValues)
        self.listOfStepStats = []
        self.attributesToDisplayInContextualMenu = []
        self.attributesToDisplayInUpdateMenu = []
        
        # Custom tooltip definitions
        self.customTooltips = {}

    
    def _apply_default_symbology_inheritance(self, attribute, value_aspects):
        """Merge attribute default symbology with the provided mapping.

        If a default symbology exists for this attribute, merge it with the provided mapping.
        Provided values override defaults (child overrides parent).

        Args:
            attribute (str): Attribute name
            value_aspects (dict): {value: SGAspect} mapping

        Returns:
            dict: Merged {value: SGAspect} mapping with defaults applied
        """
        from mainClasses.SGAspect import SGAspect

        if attribute not in self._default_symbology_by_attribute:
            return value_aspects

        default = self._default_symbology_by_attribute[attribute]

        # If default is a dict mapping, merge with provided aspects
        if isinstance(default, dict):
            merged = default.copy()
            if value_aspects:
                for value, aspect in value_aspects.items():
                    if aspect is None:
                        continue
                    if isinstance(aspect, SGAspect):
                        # Merge aspects: child overrides parent properties
                        default_aspect = merged.get(value, SGAspect())
                        if not isinstance(default_aspect, SGAspect):
                            default_aspect = SGAspect()
                        # Child aspect overrides parent for non-None properties
                        merged_aspect = SGAspect()
                        # Copy parent properties
                        for attr in dir(default_aspect):
                            if not attr.startswith('_') and not callable(getattr(default_aspect, attr)):
                                setattr(merged_aspect, attr, getattr(default_aspect, attr))
                        # Override with child properties
                        for attr in dir(aspect):
                            if not attr.startswith('_') and not callable(getattr(aspect, attr)):
                                child_val = getattr(aspect, attr)
                                if child_val is not None:
                                    setattr(merged_aspect, attr, child_val)
                        merged[value] = merged_aspect
            return merged

        # If default is a fixed SGAspect, apply it as base for all values
        elif isinstance(default, SGAspect):
            merged = {}
            for value, aspect in (value_aspects.items() if value_aspects else []):
                if aspect is None:
                    merged[value] = default
                else:
                    # Merge: child overrides parent
                    merged_aspect = SGAspect()
                    for attr in dir(default):
                        if not attr.startswith('_') and not callable(getattr(default, attr)):
                            setattr(merged_aspect, attr, getattr(default, attr))
                    for attr in dir(aspect):
                        if not attr.startswith('_') and not callable(getattr(aspect, attr)):
                            child_val = getattr(aspect, attr)
                            if child_val is not None:
                                setattr(merged_aspect, attr, child_val)
                    merged[value] = merged_aspect
            return merged

        return value_aspects

    def _create_default_symbology(self):
        """Create the default symbology from default colors.

        Returns:
            SGSymbology: Default symbology that returns the same aspect for any value
        """
        from mainClasses.SGAspect import SGAspect
        from mainClasses.SGAspectSystem import SGSymbology

        # Create a default aspect with the default colors
        default_aspect = SGAspect()
        default_aspect.background_color = self.defaultShapeColor
        default_aspect.border_color = self.defaultBorderColor
        default_aspect.border_size = self.defaultBorderWidth

        # Create a rule-based symbology that always returns the default aspect
        def default_rule(entity):
            return default_aspect

        # Create symbology with rule function (returns same aspect for any entity)
        symbology = SGSymbology("_default_", mapping=None, rule_function=default_rule)
        return symbology

    def get_default_aspect(self, entity=None):
        """Get the default aspect (color, border, style) for this entity type.

        Args:
            entity (optional): Entity instance (required by symbology.resolve_aspect)

        Returns:
            SGAspect: Default visual aspect from default_symbology
        """
        if self.default_symbology:
            aspect = self.default_symbology.resolve_aspect(entity=entity, attribute_value=None)
            if aspect:
                return aspect

        # Fallback: create aspect from old-style defaults (should not happen in normal use)
        from mainClasses.SGAspect import SGAspect
        aspect = SGAspect()
        aspect.background_color = self.defaultShapeColor
        aspect.border_color = self.defaultBorderColor
        aspect.border_size = self.defaultBorderWidth
        return aspect


    def nextId(self):
        """
        Generate and return the next available ID for entities.

        Returns:
            int: The next ID number
        """
        self.IDincr +=1
        return self.IDincr
    
    def category(self):
        """
        Return the category of entity this type represents.
        
        Returns:
            str: 'Cell' for cell types, 'Agent' for agent types, 'Tile' for tile types
            
        Raises:
            ValueError: If the entity category is not recognized
        """
        if self.isCellType: return 'Cell'
        elif self.isAgentType: return 'Agent'
        elif self.isTileType: return 'Tile'
        else: raise ValueError('Wrong or new entity type')

    # ============================================================================
    # DEVELOPER METHODS
    # ============================================================================
    def addWatcher(self, aIndicator):
        """
        Add a watcher (indicator) to monitor attribute changes.
        
        Args:
            aIndicator (SGIndicator): The indicator to add as a watcher
        """
        if aIndicator.attribute is None:
            aAtt = 'nb'
        else: aAtt = aIndicator.attribute
        if aAtt not in self.watchers.keys():
            self.watchers[aAtt]=[]
        self.watchers[aAtt].append(aIndicator)

    def doWhenAttributeChanges(self, aAttribute, callback):
        """
        Execute a callback function when an attribute changes.
        
        This method allows modelers to register a callback function that will be executed
        whenever any entity of this type has the specified attribute modified.
        
        Args:
            aAttribute (str): The attribute name to watch
            callback (callable): A function that will be executed when the attribute changes.
                                The callback should accept (entity, attribute) as parameters.
                                Example: def onOwnerChanged(entity, attribute): ...
        """
        if not callable(callback):
            raise ValueError(f"doWhenAttributeChanges: callback must be callable, got {type(callback)}")
        if aAttribute not in self.watchers.keys():
            self.watchers[aAttribute] = []
        self.watchers[aAttribute].append(callback)

    def updateWatchersOnAttribute(self, aAtt, entity=None):
        """
        Update all watchers monitoring a specific attribute.
        
        Args:
            aAtt (str): The attribute name that changed
            entity (SGEntity, optional): The entity that triggered the change. 
                                        Required for callback watchers added via doWhenAttributeChanges.
        """
        watchers_with_condition_on_entities = [item for sublist in self.watchers.values() for item in sublist if hasattr(item, 'conditionsOnEntities') and item.conditionsOnEntities]  # Filtrage des éléments
        watchers_of_the_changed_attribute = self.watchers.get(aAtt,[])
        for watcher in (watchers_of_the_changed_attribute + watchers_with_condition_on_entities):
            # Handle both SGIndicator objects and callable watchers
            if callable(watcher) and not hasattr(watcher, 'checkAndUpdate'):
                # This is a callback watcher added via doWhenAttributeChanges
                if entity is not None:
                    watcher(entity, aAtt)
            elif hasattr(watcher, 'checkAndUpdate'):
                # This is an SGIndicator
                watcher.checkAndUpdate()

    def updateWatchersOnAllAttributes(self):
        """
        Update all watchers monitoring any attribute (except population).
        """
        for aAtt, listOfWatchers in self.watchers.items():
            if aAtt == 'nb': continue
            for watcher in listOfWatchers:
                watcher.checkAndUpdate()

    def updateWatchersOnPop(self):
        """
        Update watchers monitoring population changes.
        """
        self.updateWatchersOnAttribute('nb')
    
    def updateAllWatchers(self):
        """
        Update all watchers regardless of what they monitor.
        """
        for listOfWatchers in self.watchers.values():
            for watcher in listOfWatchers:
                if callable(watcher) : continue
                watcher.checkAndUpdate()
                    
    def getColorOrColorandWidthOfFirstOccurenceOfAttAndValue(self, att, value):
        """
        Get the color or color+width for the first occurrence of an attribute-value pair.
        
        Args:
            att (str): Attribute name
            value: Attribute value
            
        Returns:
            QColor or dict: Color for shape POV, or dict with color+width for border POV
        """
        # Check first the shape colorDict 
        for aDictWith_Att_ColorDict in list(self.povShapeColor.values()):
            aAtt=list(aDictWith_Att_ColorDict.keys())[0]
            aColorDict=aDictWith_Att_ColorDict[aAtt]
            if aAtt == att:
                aColor = aColorDict.get(value)
                if aColor is not None: return aColor
        #Then check if there is a correspondance in the border colorDict
        for aDictWith_Att_ColorDict in list(self.povBorderColorAndWidth.values()):
            aAtt=list(aDictWith_Att_ColorDict.keys())[0]
            aDictOfDictsOfColorAndWidth=aDictWith_Att_ColorDict[aAtt]
            if aAtt == att:
                dictOfColorAndWidth = aDictOfDictsOfColorAndWidth.get(value)
                return dictOfColorAndWidth
        # If no matches are found, retunr the default color
        return self.defaultShapeColor

    def addWidthInPovDictOfColors(self, borderWidth, dictOfColor): 
        """
        Add width information to a dictionary of colors for border POV.
        
        Args:
            borderWidth (int): Width of the border
            dictOfColor (dict): Dictionary mapping values to colors
            
        Returns:
            dict: Dictionary mapping values to dicts with 'color' and 'width' keys
        """
        dictOfColorAndWidth ={}
        for aKey, aColor in dictOfColor.items():
            dictOfColorAndWidth[aKey] = {'color':aColor,'width':borderWidth}
        return dictOfColorAndWidth
    
    def reformatDictOfColorAndWidth(self, dictOfColorAndWidth):
        """
        Reformat a dictionary from list format to dict format for color and width.
        
        Args:
            dictOfColorAndWidth (dict): Dictionary with values as [color, width] lists
            
        Returns:
            dict: Dictionary with values as {'color': color, 'width': width} dicts
        """
        reformatedDict ={}
        for aKey, aListOfColorAndWidth in dictOfColorAndWidth.items():
            reformatedDict[aKey] = {'color':aListOfColorAndWidth[0],'width':aListOfColorAndWidth[1]}
        return reformatedDict

    def calculateAndRecordCurrentStepStats(self):
        """
        Calculate and record statistics for the current simulation step.
        
        Records quantitative and qualitative statistics for all entities,
        including population count, attribute statistics, and distributions.
        """
        currentRound =self.model.roundNumber()
        currentPhase = self.model.phaseNumber()
        quantiAttributesStats ={}
        qualiAttributesStats ={}
        if self.entities: 
            listQuantiAttributes = []
            listQualiAttributes = []
            for aAtt,aVal in self.entities[0].dictAttributes.items():  
                if type(aVal) in [int,float]:
                    listQuantiAttributes.append(aAtt)
                elif type(aVal) == str:
                    listQualiAttributes.append(aAtt) 
                # else:
                #     raise TypeError("Only int float and str are allowed")
            for aAtt in listQuantiAttributes:
                listOfValues = [aEnt.value(aAtt) for aEnt in self.entities]
                quantiAttributesStats[aAtt] = {
                    'sum': np.sum(listOfValues),
                    'mean': np.mean(listOfValues),
                    'min': np.min(listOfValues),
                    'max': np.max(listOfValues),
                    'stdev': np.std(listOfValues),
                    'histo':np.histogram(listOfValues, bins='auto')
                    }
            for aAtt in listQualiAttributes:
                listOfValues = [aEnt.value(aAtt) for aEnt in self.entities]
                qualiAttributesStats[aAtt]=Counter(listOfValues)
                type(dict(Counter(listOfValues)))

        aData = {
                'category': self.category(),
                'name': self.name,
                'round': currentRound,
                'phase': currentPhase,
                'population': len(self.entities),
                'entDefAttributes': dict(filter(lambda i: type(i[1]) in[int,float],self.dictAttributes.items())), #todo we don't used the keyword entDef anymore but we use 'type' instead.
                'quantiAttributes': quantiAttributesStats,
                'qualiAttributes': qualiAttributesStats
                    }    
        self.listOfStepStats.append(aData)

    def discoverAttributesAndValues(self):
        """
        Discovers all attributes and their possible values using multiple sources:
        1. Existing entities (real data)
        2. POVs (Points of View) - more specific, defined by modeler
        3. Default values from entityDef - fallback values
        
        Returns:
            dict: {attribute_name: [list_of_possible_values]}
        """
        discoveredAttrs = {}
        
        # Step 1: Scan all existing entities to discover attributes and values
        if self.entities:
            for entity in self.entities:
                if hasattr(entity, 'dictAttributes'):
                    for attr, value in entity.dictAttributes.items():
                        if attr not in discoveredAttrs:
                            discoveredAttrs[attr] = set()
                        discoveredAttrs[attr].add(value)
        
        # Step 2: Complete with POVs (Points of View) - more specific, defined by modeler
        if hasattr(self, 'povShapeColor'):
            for povName, povData in self.povShapeColor.items():
                for attribute, valueColorDict in povData.items():
                    if attribute not in discoveredAttrs:
                        discoveredAttrs[attribute] = set()
                    # Add all values from POVs
                    for value in valueColorDict.keys():
                        discoveredAttrs[attribute].add(value)
        
        if hasattr(self, 'povBorderColorAndWidth'):
            for povName, povData in self.povBorderColorAndWidth.items():
                for attribute, valueColorWidthDict in povData.items():
                    if attribute not in discoveredAttrs:
                        discoveredAttrs[attribute] = set()
                    # Add all values from border POVs
                    for value in valueColorWidthDict.keys():
                        discoveredAttrs[attribute].add(value)
        
        # Step 3: Complete with default values from entityDef - fallback values
        if hasattr(self, 'attributesDefaultValues'):
            for attr, defaultVal in self.attributesDefaultValues.items():
                if attr not in discoveredAttrs:
                    discoveredAttrs[attr] = set()
                
                if callable(defaultVal):
                    # For callable defaults, only add None if no other values were discovered
                    if len(discoveredAttrs[attr]) == 0:
                        discoveredAttrs[attr].add(None)  # None means "any value"
                else:
                    # For non-callable defaults, always add the value
                    discoveredAttrs[attr].add(defaultVal)
        
        # Convert sets to lists
        result = {}
        for attr, values in discoveredAttrs.items():
            result[attr] = list(values)
        
        return result
    
        
    @staticmethod
    def _capitalize_attribute_name(attribute):
        """Convert attribute name to symbology name: 'health' → 'Health', 'resource_count' → 'ResourceCount'"""
        return ''.join(word.capitalize() for word in attribute.split('_'))
    
    
    def _registerSymbologyWithModel(self, symbology, attribute, name, symbology_key=None, auto_display=True):
        """Register a symbology with the model, groups, and menu bar.

        This is a shared helper for all symbology creation methods.
        Handles: registration, grouping, menu bar, and default display.

        Args:
            symbology (SGSymbology): The created symbology object
            attribute (str): Entity attribute name
            name (str): Symbology name (already auto-derived if needed)
            symbology_key (str, optional): Pre-computed symbology key. If None, computed here.
        """
        # Compute symbology key if not provided
        if symbology_key is None:
            symbology_key = f"{name}_{self.name}"

        # Register under type-specific key
        if symbology_key not in self.model.symbologies:
            self.model.symbologies[symbology_key] = symbology

        # Register under plain name for backward compat (first type wins)
        if name not in self.model.symbologies:
            self.model.symbologies[name] = symbology

        # Register attribute mapping for resolver
        if name not in self.model.symbology_to_attribute:
            self.model.symbology_to_attribute[name] = attribute

        # Auto-create group if needed
        if name not in self.model.symbology_groups:
            self.model.symbology_groups[name] = SGSymbologyGroup(name)

        group = self.model.symbology_groups[name]
        group.add_symbology(self.name, symbology)

        # Register in menu bar (only if visible_in_menu=True)
        if getattr(symbology, 'visible_in_menu', True):  # Default to True for backward compat
            self.model._addOrUpdateGroupMenuItem(name)
            self.model.addEntTypeSymbologyinMenuBar(self, name, isBorder=False)

        # Auto-display first symbology created for each attribute (if auto_display=True)
        # Subsequent symbologies for the same attribute don't auto-display (user can switch via menu)
        if auto_display and attribute not in self._first_symbology_by_attribute:
            self._first_symbology_by_attribute[attribute] = name
            # Only call displaySymbology if this is ALSO the first symbology for this entity type
            # This ensures multiple attributes can have their first symbologies auto-active
            current_active = self.model.active_symbologies_by_type.get(self.name, [])
            if not current_active:
                # No symbologies active yet for this type, use displaySymbology which handles menu updates
                self.displaySymbology(name)
            else:
                # Already have active symbologies, add this one (cumulative for different attributes)
                self.model._addActiveSymbologies(self.name, name)
    
    # ============================================================================
    # OLD POV SYSTEM METHODS - DEPRECTAED
    # ============================================================================
    # LEGACY POV COMPATIBILITY WRAPPERS
    # ============================================================================

    def newPov(self,nameOfPov,concernedAtt,dictOfColor):
        """
        Declare a new Point of View for the entityType.

        DEPRECATED: Use newSymbology() instead.
        This method is maintained for backward compatibility with existing games.

        Args:
            nameOfPov (str): name of POV, will appear in the interface
            concernedAtt (str): name of the attribut concerned by the declaration
            dictofColors (dict): a dictionary with all the attribut values, and for each one a Qt.Color

        """
        # Phase 2: Delegate to newSymbology() with backward compat
        # Convert POV name to symbology name (capitalize)
        symbology_name = self._capitalize_attribute_name(nameOfPov)

        # Check if we've already created a symbology with this auto-derived name
        # If so, use an explicit name to avoid conflict
        if symbology_name in self.model.symbologies:
            # Fall back to old POV system for backward compat
            self.povShapeColor[nameOfPov]={str(concernedAtt):dictOfColor}
            self.model.addEntTypeSymbologyinMenuBar(self,nameOfPov)
            if len(self.povShapeColor)==1:
                self.displayPov(nameOfPov)
        else:
            # Use new symbology system
            try:
                self.newSymbology(concernedAtt, dictOfColor, name=symbology_name)
            except ValueError:
                # If newSymbology fails, fall back to old POV system
                self.povShapeColor[nameOfPov]={str(concernedAtt):dictOfColor}
                self.model.addEntTypeSymbologyinMenuBar(self,nameOfPov)
                if len(self.povShapeColor)==1:
                    self.displayPov(nameOfPov)

    
    def newBorderPov(self, nameOfPov, concernedAtt, dictOfColor, borderWidth=3):
        """
        Declare a new Point of View (only for border color).
        Args:
            nameOfPov (str): name of POV, will appear in the interface
            aAtt (str): name of the attribut
            DictofColors (dict): a dictionary with all the attribut values, and for each one a Qt.Color (https://doc.qt.io/archives/3.3/qcolor.html)        """
        dictOfColorAndWidth = self.addWidthInPovDictOfColors(borderWidth,dictOfColor)
        self.povBorderColorAndWidth[nameOfPov]={str(concernedAtt):dictOfColorAndWidth}
        self.model.addEntTypeSymbologyinMenuBar(self,nameOfPov,isBorder=True)

    def newBorderPovColorAndWidth(self, nameOfPov, concernedAtt, dictOfColorAndWidth):
        """
        Declare a new Point of View (only for border color).
        Args:
            nameOfPov (str): name of POV, will appear in the interface
            aAtt (str): name of the attribut
            DictofColorsAndWidth (dict): a dictionary with all the attribut values, and for each one a Qt.Color (https://doc.qt.io/archives/3.3/qcolor.html)
        """
        dictOfColorAndWidth = self.reformatDictOfColorAndWidth(dictOfColorAndWidth)
        self.povBorderColorAndWidth[nameOfPov]={str(concernedAtt):dictOfColorAndWidth}
        self.model.addEntTypeSymbologyinMenuBar(self,nameOfPov,isBorder=True)

    def displayPov(self,nameOfPov):
        """
        Displays the symbology for the specified Point of View.
        Args:
            nameOfPov (str): The name of the Point of View to display.
        """
        self.model.checkSymbologyinMenuBar(self,nameOfPov)


    def displayBorderPov(self,nameOfBorderPov):
        """
        Displays the border symbology for the specified Point of View.
        Args:
            nameOfBorderPov (str): The name of the border Point of View to display.
        """
        self.model.checkSymbologyinMenuBar(self,nameOfBorderPov,borderSymbology=True)


    # ============================================================================
    # MODELER METHODS
    # ============================================================================
     # ============================================================================
    def __MODELER_METHODS__(self):
        pass
    # ============================================================================
    # NEW/ADD/SET METHODS
    # ============================================================================
    # ============================================================================
    # SET METHODS
    # ============================================================================
    def __MODELER_METHODS__SET__(self):
        pass

    def setDefaultValue(self, aAtt, aDefaultValue):
        """
        Set a default value for a specific attribute.
        
        Args:
            aAtt (str): Name of the attribute
            aDefaultValue: Default value for the attribute (can be a callable)
        """
        self.attributesDefaultValues[aAtt] = aDefaultValue
    
    def setDefaultValues(self, aDictOfAttributesAndValues):
        """
        Set default values for multiple attributes.
        
        Args:
            aDictOfAttributesAndValues (dict): Dictionary mapping attribute names to their default values
        """
        for att, defValue in aDictOfAttributesAndValues.items():
            self.attributesDefaultValues[att] = defValue

    def setDefaultValues_randomChoice(self, mapping):
        """
        Set default values with automatic random choice conversion for lists/tuples.
        
        This convenience helper sets default values where each entry can be a scalar, 
        a callable, or a list/tuple of choices. If a value is a list/tuple, it is 
        automatically converted to a lambda that returns random.choice(value).
        
        Args:
            mapping (dict): Dictionary mapping attribute names to values or choice lists
            
        Example:
            setDefaultValues_randomChoice({
                "health": ["good", "bad"],
                "hunger": ("good", "bad"),
                "speed": 3
            })
        is equivalent to:
            setDefaultValues({
                "health": lambda: random.choice(["good", "bad"]),
                "hunger": lambda: random.choice(("good", "bad")),
                "speed": 3
            })
        """
        import random
        prepared = {}
        for att, val in mapping.items():
            if isinstance(val, (list, tuple)):
                prepared[att] = (lambda choices=tuple(val): (lambda: random.choice(choices)))()
            else:
                prepared[att] = val
        self.setDefaultValues(prepared)

    def setDefaultValues_randomNumeric(self, mapping):
        """
        Set default numeric values with automatic random distribution conversion.
        
        This convenience helper sets default values with automatic conversion to random
        distribution functions based on concise specification formats.
        
        Args:
            mapping (dict): Dictionary mapping attribute names to distribution specs
            
        Supported specs per attribute:
          - (min, max) of ints  -> lambda: random.randint(min, max)
          - (min, max) of floats-> lambda: random.uniform(min, max)
          - range(start, stop[, step]) -> lambda: random.randrange(start, stop+step, step)  [stop is INCLUSIVE]
          - {"uniform": (a, b)} -> lambda: random.uniform(a, b)
          - {"randint": (a, b)} -> lambda: random.randint(a, b)
          - {"normal": (mu, sigma)} or {"gauss": (mu, sigma)} -> lambda: random.gauss(mu, sigma)
          - {"choice": [v1, v2, ...]} -> lambda: random.choice([...])
        Any other value is forwarded as-is (including already-callable values).

        Example:
            setDefaultValues_randomNumeric({
                "age": (10, 18),              # randint 10..18
                "speed": (0.5, 2.0),          # uniform 0.5..2.0
                "index": range(0, 100, 5),    # randrange with stop inclusive (includes 100 if aligned)
                "height": {"normal": (170, 10)},
                "state": {"choice": ["A", "B", "C"]},
            })
        """
        import random
        import numbers
        prepared = {}
        for att, spec in mapping.items():
            # range() → make stop inclusive by adding one step
            if isinstance(spec, range):
                start, stop, step = spec.start, spec.stop, spec.step
                if step == 0:
                    prepared[att] = spec
                else:
                    inclusive_stop = stop + step
                    prepared[att] = (lambda a=start, b=inclusive_stop, c=step: (lambda: random.randrange(a, b, c)))()
            # tuple/list of 2 -> randint or uniform
            elif isinstance(spec, (list, tuple)) and len(spec) == 2:
                lo, hi = spec[0], spec[1]
                if isinstance(lo, numbers.Integral) and isinstance(hi, numbers.Integral):
                    prepared[att] = (lambda a=int(lo), b=int(hi): (lambda: random.randint(a, b)))()
                elif isinstance(lo, numbers.Real) and isinstance(hi, numbers.Real):
                    prepared[att] = (lambda a=float(lo), b=float(hi): (lambda: random.uniform(a, b)))()
                else:
                    prepared[att] = spec
            # dict distribution spec
            elif isinstance(spec, dict) and len(spec) == 1:
                name, params = next(iter(spec.items()))
                if name == "uniform" and isinstance(params, (list, tuple)) and len(params) == 2:
                    a, b = float(params[0]), float(params[1])
                    prepared[att] = (lambda x=a, y=b: (lambda: random.uniform(x, y)))()
                elif name in ("randint", "randrange") and isinstance(params, (list, tuple)) and len(params) >= 2:
                    a, b = int(params[0]), int(params[1])
                    prepared[att] = (lambda x=a, y=b: (lambda: random.randint(x, y)))()
                elif name in ("gauss", "normal") and isinstance(params, (list, tuple)) and len(params) == 2:
                    mu, sigma = float(params[0]), float(params[1])
                    prepared[att] = (lambda m=mu, s=sigma: (lambda: random.gauss(m, s)))()
                elif name == "choice" and isinstance(params, (list, tuple)):
                    choices = tuple(params)
                    prepared[att] = (lambda ch=choices: (lambda: random.choice(ch)))()
                else:
                    prepared[att] = spec
            else:
                prepared[att] = spec
        self.setDefaultValues(prepared)

    def setEntities(self, aAttribute, aValue, condition=None):
        """
        Set the value of attribut value of all entities

        Args:
            aAttribute (str): Name of the attribute to set
            aValue (str): Value to set the attribute to
            condition (lambda function): a condition on the entity can be used to select only some entities
        """
        for ent in self.getEntities(condition):
            ent.setValue(aAttribute, aValue)

    def setEntities_randomChoice(self, aAttribute, aValue, condition=None):
        """
        Set random choice values for all entities matching the condition.
        
        This method sets the same randomly chosen value for all entities that match
        the given condition. The value is chosen once and applied to all entities.
        
        Args:
            aAttribute (str): The attribute name to set
            aValue (list or tuple): List/tuple of possible values to choose from
            condition (callable, optional): Condition function to filter entities
            
        Example:
            # Set random health status for all agents
            agentType.setEntities_randomChoice("health", ["good", "bad", "excellent"])
            
            # Set random type for only forest cells
            cellType.setEntities_randomChoice("terrain", ["oak", "pine"], 
                                            condition=lambda c: c.getValue("type") == "forest")
        """
        import random
        chosen_value = random.choice(aValue)
        for ent in self.getEntities(condition):
            ent.setValue(aAttribute, chosen_value)

    def setEntities_randomNumeric(self, aAttribute, aValue, condition=None):
        """
        Set random numeric values for all entities matching the condition.
        
        This method sets random numeric values for all entities that match the given
        condition. Each entity gets a different random value based on the specified
        distribution or range.
        
        Args:
            aAttribute (str): The attribute name to set
            aValue: Distribution specification (see supported formats below)
            condition (callable, optional): Condition function to filter entities
            
        Supported distribution formats:
          - (min, max) of ints  -> random.randint(min, max)
          - (min, max) of floats-> random.uniform(min, max)
          - range(start, stop[, step]) -> random.randrange(start, stop+step, step)
          - {"uniform": (a, b)} -> random.uniform(a, b)
          - {"randint": (a, b)} -> random.randint(a, b)
          - {"normal": (mu, sigma)} or {"gauss": (mu, sigma)} -> random.gauss(mu, sigma)
          - {"choice": [v1, v2, ...]} -> random.choice([...])
            
        Example:
            # Set random age between 18-65 for all agents
            agentType.setEntities_randomNumeric("age", (18, 65))
            
            # Set random speed for only active agents
            agentType.setEntities_randomNumeric("speed", (0.5, 2.0), 
                                              condition=lambda a: a.getValue("active"))
            
            # Set normal distributed height
            agentType.setEntities_randomNumeric("height", {"normal": (170, 10)})
            
            # Set random choice from list
            agentType.setEntities_randomNumeric("status", {"choice": ["A", "B", "C"]})
        """
        import random
        import numbers
        
        # Generate random value function based on distribution spec
        def generate_random_value():
            # range() → make stop inclusive by adding one step
            if isinstance(aValue, range):
                start, stop, step = aValue.start, aValue.stop, aValue.step
                if step == 0:
                    return start
                else:
                    inclusive_stop = stop + step
                    return random.randrange(start, inclusive_stop, step)
            # tuple/list of 2 -> randint or uniform
            elif isinstance(aValue, (list, tuple)) and len(aValue) == 2:
                lo, hi = aValue[0], aValue[1]
                if isinstance(lo, numbers.Integral) and isinstance(hi, numbers.Integral):
                    return random.randint(int(lo), int(hi))
                elif isinstance(lo, numbers.Real) and isinstance(hi, numbers.Real):
                    return random.uniform(float(lo), float(hi))
                else:
                    return aValue
            # dict distribution spec
            elif isinstance(aValue, dict) and len(aValue) == 1:
                name, params = next(iter(aValue.items()))
                if name == "uniform" and isinstance(params, (list, tuple)) and len(params) == 2:
                    a, b = float(params[0]), float(params[1])
                    return random.uniform(a, b)
                elif name in ("randint", "randrange") and isinstance(params, (list, tuple)) and len(params) >= 2:
                    a, b = int(params[0]), int(params[1])
                    return random.randint(a, b)
                elif name in ("gauss", "normal") and isinstance(params, (list, tuple)) and len(params) == 2:
                    mu, sigma = float(params[0]), float(params[1])
                    return random.gauss(mu, sigma)
                elif name == "choice" and isinstance(params, (list, tuple)):
                    return random.choice(params)
                else:
                    return aValue
            else:
                return aValue
        
        # Apply random values to all matching entities
        for ent in self.getEntities(condition):
            random_value = generate_random_value()
            ent.setValue(aAttribute, random_value)

    def setEntities_randomChoicePerEntity(self, aAttribute, aValue, condition=None):
        """
        Set random choice values for each entity individually.

        This method sets a different randomly chosen value for each entity that matches
        the given condition. Each entity gets its own random choice from the list.

        Args:
            aAttribute (str): The attribute name to set
            aValue (list or tuple): List/tuple of possible values to choose from
            condition (callable, optional): Condition function to filter entities

        Example:
            # Set random health status for each agent individually
            agentType.setEntities_randomChoicePerEntity("health", ["good", "bad", "excellent"])

            # Set random terrain for each forest cell individually
            cellType.setEntities_randomChoicePerEntity("terrain", ["oak", "pine", "birch"],
                                                     condition=lambda c: c.getValue("type") == "forest")
        """
        for ent in self.getEntities(condition):
            ent.setValue_randomChoice(aAttribute, aValue)

    def setEntities_withGradient(self, aAttribute, min_value, max_value, ordering_criteria=None,
                                 interpolation='linear', decimals=0, condition=None):
        """
        Set gradient values for entities (from min to max).

        Distributes values progressively from min_value to max_value across all entities.
        Entities are ordered by ID (default) or by a specified attribute.

        Args:
            aAttribute (str): The attribute name to set
            min_value (int/float): Minimum value for the gradient
            max_value (int/float): Maximum value for the gradient
            ordering_criteria (str, optional): Attribute name to sort entities by.
                If None, entities are sorted by ID (default).
            interpolation (str, optional): Interpolation method ('linear', 'log', 'exp', 'sigmoid').
                Default: 'linear'
            decimals (int, optional): Number of decimal places for rounding.
                Default: 0 (returns integers)
            condition (callable, optional): Condition function to filter entities.
                Example: lambda e: e.value("type") == "active"

        Example:
            # Set score from 0-100 across all cells (ordered by ID, as integers)
            cellType.setEntities_withGradient("score", 0, 100)

            # Set temperature from 10-40 with 1 decimal, ordered by x-coordinate
            cellType.setEntities_withGradient("temperature", 10, 40,
                                             ordering_criteria="xCoord", decimals=1)

            # Set health from 50-100 with log interpolation
            agentType.setEntities_withGradient("health", 50, 100, interpolation='log')

            # Set altitude from 0-1000 with exp curve, ordered by y-coordinate
            cellType.setEntities_withGradient("altitude", 0, 1000,
                                             ordering_criteria="yCoord", interpolation='exp')
        """
        import math

        # Get entities matching condition
        entities = self.getEntities(condition)

        if not entities:
            return

        # Sort entities by ordering criteria
        if ordering_criteria:
            try:
                entities = sorted(entities, key=lambda e: e.value(ordering_criteria))
            except Exception:
                # If ordering fails, use original order
                pass
        else:
            # Default: sort by ID
            entities = sorted(entities, key=lambda e: e.id)

        # Calculate gradient values and assign them
        num_entities = len(entities)
        if num_entities == 1:
            # Single entity: use max value
            value = round(max_value, decimals) if decimals > 0 else int(max_value)
            entities[0].setValue(aAttribute, value)
        else:
            # Multiple entities: distribute across range
            for i, ent in enumerate(entities):
                # Calculate progress (0 to 1)
                progress = i / (num_entities - 1)

                # Apply interpolation curve
                if interpolation == 'log':
                    # Logarithmic: soft start
                    progress = math.log(progress + 1) / math.log(2)
                elif interpolation == 'exp':
                    # Exponential: fast start
                    progress = progress ** 2
                elif interpolation == 'sigmoid':
                    # Sigmoid: slow → fast → slow
                    progress = 1 / (1 + math.exp(-12 * (progress - 0.5)))
                # else: linear (no transformation)

                # Clamp progress to [0, 1]
                progress = max(0, min(1, progress))

                # Calculate value
                value = min_value + (max_value - min_value) * progress

                # Round to decimals
                if decimals > 0:
                    value = round(value, decimals)
                else:
                    value = int(round(value))

                ent.setValue(aAttribute, value)

    def setTooltip(self, tooltipName, tooltipValue):
        """
        Set a custom tooltip option for entities of this definition.
        
        Args:
            tooltipName (str): Name of the tooltip option (will appear in menu)
            tooltipValue: Value to display in tooltip. Can be:
                - str: Attribute name to display
                - callable: Function that takes entity and returns tooltip text
                - Any other value: Will be converted to string
        
        Example:
            # Display health attribute
            agentDef.setTooltip("Health", "health")
            
            # Display custom calculated value
            agentDef.setTooltip("Status", lambda entity: f"Health: {entity.value('health')}")
            
            # Display static text
            agentDef.setTooltip("Info", "Agent Information")
        """
        self.customTooltips[tooltipName] = tooltipValue
        
        # Update the tooltip menu in the model if it exists and is already initialized
        if hasattr(self.model, 'tooltipMenu') and self.model.tooltipMenu is not None:
            self.model.updateTooltipMenu()


    def setRandomEntity(self, aAttribute, aValue, condition=None):
        """
        Apply a value to a random entity

        Args:
            aAttribute (str): Name of the attribute to set.
            aValue (str): Value to set the attribute to
        """
        self.getRandomEntity(condition=condition).setValue(aAttribute, aValue)

    def setRandomEntity_withValue(self, aAttribut, aValue, conditionAtt, conditionVal, condition=None):
        """
        To apply a value to a random entity with a certain value

        Args:
            aAttribut (str): Name of the attribute to set.
            aValue (str): Value to set the attribute to
        """
        self.getRandomEntity_withValue(conditionAtt, conditionVal, condition).setValue(aAttribut, aValue)

    def setRandomEntity_withValueNot(self, aAttribut, aValue, conditionAtt, conditionVal, condition=None):
        """
       To apply a value to a random entity not having a certain value

        Args:
            aAttribut (str): Name of the attribute to set.
            aValue (str): Value to set the attribute to
        """
        self.getRandomEntity_withValueNot(conditionAtt, conditionVal, condition).setValue(aAttribut, aValue)

    def setRandomEntities(self, aAttribute, aValue, numberOfEntities=1, condition=None):
        """
        Applies the same attribut value for a random number of entities

        Args:
            aAttribute (str): Name of the attribute to set.
            aValue (str): Value to set the attribute to
            numberOfEntities (int): number of entities
        """
        aList = self.getRandomEntities(numberOfEntities, condition)
        if aList == []:
            return False
        for ent in aList:
            ent.setValue(aAttribute, aValue)

    def setRandomEntities_withValue(self, aAttribut, aValue, numberOfEntities, conditionAtt, conditionVal, condition=None):
        """
        To apply a value to some random entities with a certain value

        Args:
            aAttribut (str): Name of the attribute to set.
            aValue (str): Value to set the attribute to
            numberOfEntities (int): number of entities
        """
        for ent in self.getRandomEntities_withValue(numberOfEntities, conditionAtt, conditionVal, condition):
            ent.setValue(aAttribut, aValue)

    def setRandomEntities_withValueNot(self, aAttribut, aValue, numberOfEntities, conditionAtt, conditionVal, condition=None):
        """
        To apply a value to some random entities noty having a certain value

        Args:
            aAttribut (str): Name of the attribute to set.
            aValue (str): Value to set the attribute to
            numberOfEntities (int): number of entities
        """
        for ent in self.getRandomEntities_withValueNot(numberOfEntities, conditionAtt, conditionVal, condition):
            ent.setValue(aAttribut, aValue)

    def setEntities_withColumn(self, aAttribute, aValue, aColumnNumber):
        """
        Set the value of attribut to all entities in a specified column

        Args:
            aAttribute (str): Name of the attribute to set.
            aValue (str): Value to set the attribute to
            aColumnNumber (int): a column number

        """
        for ent in self.getEntities_withColumn(aColumnNumber):
            ent.setValue(aAttribute, aValue)

    def setEntities_withRow(self, aAttribute, aValue, aRowNumber):
        """
        Set the value of attribut to all entities in a specified row

        Args:
            aAttribute (str): Name of the attribute to set.
            aValue (str): Value to set the attribute to
            aRowNumber (int): a row number

        """
        for ent in self.getEntities_withRow(aRowNumber):
            ent.setValue(aAttribute, aValue)

    def copyValue_forAllEntities(self,  source_att, target_att,  condition=None):
        """
        Copy the value of an attribut (source_att) in another attribute (target_att), for all the entities compliant with the condition.
        Args:
            source_att (str): Name of the attribute copied
            target_att  (str): Name of the attribute set
            condition (lambda function, optional): a condition on the entity can be used to select only some entities
        """
        for ent in self.getEntities(condition):
            ent.copyValue(source_att, target_att)

    #todo could be interesting to add a method to copy value of one entity to another entity (or to entities compliant with a condition)


    def setDefaultSymbology(self, attribute=None, value_aspects=None, background_color=None, border_color=None, border_size=None):
        """Redefine the default symbology (visual style) for this entity type or a specific attribute.

        Supports two modes:
        1. ATTRIBUTE-SPECIFIC DEFAULT (NEW):
           - setDefaultSymbology("landUse", {value: SGAspect, ...})  # Mapping inheritance
           - setDefaultSymbology("landUse", aspect_object)            # Fixed aspect for all values
           All symbologies created for this attribute inherit the mapping.

        2. ENTITY-WIDE DEFAULT (OLD, backward compat):
           - setDefaultSymbology(background_color="green", border_color="darkgreen", border_size=2)
           Sets default colors for the entire entity type.

        Args:
            attribute (str, optional): Attribute name (for mode 1). If provided, value_aspects is required.
            value_aspects (dict or SGAspect, optional):
                - dict: {value: SGAspect} mapping (inherited by all symbologies for this attribute)
                - SGAspect: Fixed aspect applied to all values
            background_color (str or QColor, optional): Background color (mode 2, old style)
            border_color (str or QColor, optional): Border color (mode 2, old style)
            border_size (int, optional): Border width in pixels (mode 2, old style)

        Example (NEW - attribute-specific):
            Cell.setDefaultSymbology("landUse", {
                "grass": Qt.green,
                "forest": Qt.darkGreen
            })

        Example (OLD - entity-wide):
            Sheep.setDefaultSymbology(background_color="green", border_color="darkgreen", border_size=2)
        """
        # MODE 1: Attribute-specific default (NEW)
        if attribute is not None and value_aspects is not None:
            if not hasattr(self, '_default_symbology_by_attribute'):
                self._default_symbology_by_attribute = {}

            # Store the default mapping for this attribute
            # It will be inherited by all symbologies created for this attribute
            self._default_symbology_by_attribute[attribute] = value_aspects

            # Create an implicit symbology for this default and auto-display it
            # This ensures the colors are actually shown on the grid
            default_symbology_name = f"_default_{attribute}"
            self.newSymbology(
                attribute,
                value_aspects,
                name=default_symbology_name,
                visible_in_menu=False,  # Hide from menu (it's implicit)
                auto_display=True  # Always display (it's the default)
            )
            return

        # MODE 2: Entity-wide default (OLD, backward compat)
        # Update old-style properties for backward compatibility
        if background_color is not None:
            self.defaultShapeColor = background_color
        if border_color is not None:
            self.defaultBorderColor = border_color
        if border_size is not None:
            self.defaultBorderWidth = border_size

        # Recreate default_symbology with new colors
        self.default_symbology = self._create_default_symbology()

    
    # ============================================================================
    # NEW METHODS  # ASPECT SYSTEM (HIERARCHICAL SYMBOLOGY) - NEW API
    # ============================================================================
    def __MODELER_METHODS__NEW__(self):
        pass

    def newModelAction(self, actions=None, conditions=None, feedbacks=None):
        """
        Create an SGModelAction_OnEntities targeting entities of this definition.

        Args:
            actions (callable | list[callable]): Action(s) with signature action(aEntity)
            conditions (callable | list[callable]): Condition(s) with signature condition(aEntity)
            feedbacks (callable | list[callable] | SGModelAction): Feedback action(s)
        """
        actions = actions or []
        conditions = conditions or []
        feedbacks = feedbacks or []
        model_action = SGModelAction_OnEntities(sgModel=self.model, actions=actions, conditions=conditions, feedbacks=feedbacks, entities= (lambda: self.getEntities()))
        self.model.id_modelActions += 1
        model_action.id = self.model.id_modelActions
        return model_action
    

    def newSymbology(self, attribute, value_aspects=None, name=None, visible_in_menu=True, auto_display=True, **shared_aspect):
        """
        Declare a new symbology for nominal/discrete attribute values.

        **For different symbology types, use specialized methods:**
        - `newSymbologyGradient()` for continuous color gradients
        - `newSymbologyClassified()` for interval classification (quantiles, etc.)
        - `newSymbologyRule()` for rule-based logic (custom functions)
        - `newSymbology()` for discrete nominal values only

        This method creates categorical (discrete) symbologies mapping specific values to visual aspects.

        PATTERN 1 (Category - colors only):
            newSymbology("health", {100: QColor("green"), 50: QColor("red")})

        PATTERN 2 (Category - with borders, via aspect_defaults):
            newSymbology("health", {100: QColor("green"), 50: QColor("red")}, border_size=2, border_color="darkgreen")

        PATTERN 3 (Category - simplified dict for border customization):
            newSymbology("health", {
                100: {"bg": "green", "border": "darkgreen", "size": 2, "style": "solid"},
                50: {"bg": "orange", "border": "darkorange", "size": 1, "style": "dashed"}
            })

        PATTERN 4 (Category - full control with SGAspect):
            aspect_100 = SGAspect()
            aspect_100.background_color = "green"
            aspect_100.border_color = "darkgreen"
            aspect_100.border_size = 2
            newSymbology("health", {100: aspect_100, ...})

        Args:
            attribute (str): Entity attribute name (e.g., 'health')
            value_aspects (dict, optional): {value: SGAspect} or {value: QColor} (auto-converts)
            name (str, optional): Symbology name
                - If None: auto-derived from attribute (e.g., 'health' → 'Health')
                - If provided: use explicitly (required for multiple symbologies per attribute)
            visible_in_menu (bool): Whether to show in menu (default True)
            auto_display (bool): Whether to auto-display if first for this attribute (default True)
                                Set to False to create a symbology without auto-displaying it
            **shared_aspect: SGAspect properties applied to ALL values in mapping.
                            Example: newSymbology("health", {...}, border_size=2, border_color="black")
                            Will apply border_size=2 and border_color="black" to all health values.
                            Supports any SGAspect property: text_color, text_size, border_size, border_color, etc.

        Raises:
            ValueError: If trying to create 2nd symbology with same auto-derived name
        """
        # Auto-derive name if not provided
        auto_derived = False
        if name is None:
            name = self._capitalize_attribute_name(attribute)
            auto_derived = True

        # Check for conflict
        if auto_derived and name in self._auto_derived_symbologies:
            raise ValueError(
                f"Cannot create 2nd symbology with auto-derived name '{name}' in {self.name}. "
                f"Use name= parameter for explicit name. Example: newSymbology(..., name='{name}Alternate')"
            )

        if auto_derived:
            self._auto_derived_symbologies.add(name)

        # Adapter: Convert old-style aspects (value: QColor) to new-style (value: SGAspect)
        # Store max value for classifications before processing value_aspects
        max_value = value_aspects.get('__max_value__', None) if value_aspects else None

        adapted_mapping = {}
        if value_aspects:
            for value, symbol in value_aspects.items():
                # Skip the special __max_value__ key
                if value == '__max_value__':
                    continue
                if isinstance(symbol, SGAspect):
                    # Already SGAspect
                    aspect = symbol
                    adapted_mapping[value] = aspect
                elif isinstance(symbol, dict):
                    # New simplified format: {'bg': color, 'border': color, 'size': width, 'style': style}
                    if 'bg' in symbol or 'border' in symbol:
                        aspect = SGAspect()
                        if 'bg' in symbol:
                            aspect.background_color = symbol['bg']
                        if 'border' in symbol:
                            aspect.border_color = symbol['border']
                        if 'size' in symbol:
                            aspect.border_size = symbol['size']
                        if 'style' in symbol:
                            aspect.border_style = symbol['style']
                        adapted_mapping[value] = aspect
                    elif 'color' in symbol:
                        # Old border format: {'color': QColor, 'width': int}
                        aspect = SGAspect()
                        aspect.border_color = symbol['color']
                        aspect.border_size = symbol.get('width', 1)
                        adapted_mapping[value] = aspect
                    else:
                        # Unknown dict format - skip
                        adapted_mapping[value] = symbol
                else:
                    # Old color format: QColor or color string
                    aspect = SGAspect()
                    aspect.background_color = symbol
                    adapted_mapping[value] = aspect

        # Apply shared_aspect to all values in mapping
        for value, aspect in adapted_mapping.items():
            if isinstance(aspect, SGAspect):
                # Apply shared properties for any property not already set
                for key, default_value in shared_aspect.items():
                    # Map common aliases to SGAspect properties
                    if key == 'bg':
                        if aspect.background_color is None:
                            aspect.background_color = default_value
                    elif key == 'border':
                        if aspect.border_color is None:
                            aspect.border_color = default_value
                    elif key == 'size' or key == 'border_size':
                        if aspect.border_size is None:
                            aspect.border_size = default_value
                    elif key == 'style' or key == 'border_style':
                        if aspect.border_style is None:
                            aspect.border_style = default_value
                    else:
                        # Direct SGAspect property name
                        if hasattr(aspect, key) and getattr(aspect, key) is None:
                            setattr(aspect, key, default_value)

        # Re-add max_value for classifications (if it existed in original mapping)
        if max_value is not None:
            adapted_mapping['__max_value__'] = max_value

        # Apply default symbology inheritance (if exists for this attribute)
        adapted_mapping = self._apply_default_symbology_inheritance(attribute, adapted_mapping)

        # Create unique symbology for this type
        symbology_key = f"{name}_{self.name}"

        if symbology_key not in self.model.symbologies:
            symbology = SGSymbology(name, mapping=adapted_mapping)
        else:
            symbology = self.model.symbologies[symbology_key]

        # Set visibility flag
        symbology.visible_in_menu = visible_in_menu

        # Register with model (common for all symbology types)
        self._registerSymbologyWithModel(symbology, attribute, name, symbology_key, auto_display=auto_display)

        # Mark symbology type if not already marked
        if not hasattr(symbology, 'is_gradient'):
            symbology.is_gradient = False
        if not hasattr(symbology, 'is_classification'):
            symbology.is_classification = False
        if not symbology.is_gradient and not symbology.is_classification:
            symbology.is_nominal = True

        return symbology


    def newSymbologyGradient(self, attribute, value_aspects, interpolation='linear', name=None, visible_in_menu=True, **shared_aspect):
        """
        Create a gradient symbology with smooth color interpolation between key points.

        Use this for continuous attributes that should display as color gradients.

        Args:
            attribute (str): Entity attribute name (e.g., 'temperature', 'pollution')
            value_aspects (dict): {value: SGAspect} where value is a key point on the gradient
                               - Intermediate values are automatically interpolated
                               - Example: {0: blue_aspect, 100: red_aspect}
            interpolation (str): Interpolation method between key points
                               - 'linear': uniform color transition (default)
                               - 'log': smooth transition (good for exponential data)
                               - 'exp': fast start, slow end (good for power laws)
                               - 'sigmoid': S-curve (good for bounded growth)
            name (str, optional): Symbology name
                                - If None: auto-derived from attribute (e.g., 'temperature' → 'Temperature')
                                - If provided: use explicitly (required for multiple symbologies per attribute)
            **shared_aspect: SGAspect properties applied to all key points

        Returns:
            SGSymbology: The created symbology object

        Example:
            # Create a temperature gradient: cold (blue) → hot (red)
            Cells.newSymbologyGradient(
                "temperature",
                {0: SGAspect(background_color="blue"),
                 100: SGAspect(background_color="red")},
                interpolation="sigmoid",
                name="TemperatureGradient"
            )
        """
        # Call newSymbology (without interpolation parameter - set it after)
        symbology = self.newSymbology(
            attribute, value_aspects,
            name=name,
            visible_in_menu=visible_in_menu,
            **shared_aspect
        )
        # Mark as gradient symbology and set interpolation
        symbology.is_gradient = True
        symbology.interpolation = interpolation
        return symbology

    def newSymbologyClassified(self, attribute, value_aspects, name=None, visible_in_menu=True, **shared_aspect):
        """
        Create a classification symbology that maps discrete intervals to colors.

        Use this for continuous attributes that should be binned into categories.
        The mapping values typically come from SGClassifier methods.

        Args:
            attribute (str): Entity attribute name (e.g., 'income_level', 'risk_category')
            value_aspects (dict): {interval_bound: SGAspect} representing class intervals
                               - Keys are interval boundaries (from SGClassifier)
                               - Each value gets the corresponding aspect color/style
                               - Linear interpolation is automatically applied for intermediate values
                               - Example (from quantile): {20: red_aspect, 40: yellow_aspect, 60: green_aspect}
            name (str, optional): Symbology name
                                - If None: auto-derived from attribute
                                - If provided: use explicitly (required for multiple symbologies per attribute)
            **shared_aspect: SGAspect properties applied to all class intervals

        Returns:
            SGSymbology: The created symbology object

        Example:
            # Create classification from SGClassifier.classify_quantile()
            quantile_mapping = SGClassifier.classify_quantile(
                entities=Cells.entities,
                attribute="salary",
                num_classes=4
            )
            Cells.newSymbologyClassified(
                "salary",
                quantile_mapping,
                name="SalaryQuantiles"
            )
        """
        # Create symbology for discrete classes
        # Each value is mapped to its class based on the boundary it falls into
        symbology = self.newSymbology(
            attribute, value_aspects,
            name=name,
            visible_in_menu=visible_in_menu,
            **shared_aspect
        )
        # Mark as classification so legend displays classes, not gradient bar
        symbology.is_classification = True
        return symbology

    def newSymbologyExtended(self, flat_spec, name, visible_in_menu=True):
        """
        Create a combined (extended) symbology with ultra-simple syntax.

        Pass a flat list alternating attributes and value mappings.
        Automatically creates a hierarchy where each level extends the previous.

        Args:
            flat_spec (list): Flat list of [attribute1, mapping1, attribute2, mapping2, ...]
                            - Even indices (0, 2, 4...): attribute names
                            - Odd indices (1, 3, 5...): value_aspects dictionaries
            name (str): Final symbology name (the deepest level)
            visible_in_menu (bool): Whether to show final symbology in menu (default True)

        Returns:
            SGSymbology: The final (deepest) symbology in the chain

        Example:
            # Creates 2-level hierarchy: landUse (base) + ProtectionLevel (extended)
            sym = Cell.newSymbologyCombined([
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
        """
        if len(flat_spec) < 2 or len(flat_spec) % 2 != 0:
            raise ValueError("flat_spec must have even length: [attr1, mapping1, attr2, mapping2, ...]")

        # Extract pairs of (attribute, mapping)
        pairs = []
        for i in range(0, len(flat_spec), 2):
            attribute = flat_spec[i]
            mapping = flat_spec[i + 1]
            pairs.append((attribute, mapping))

        if len(pairs) == 0:
            raise ValueError("At least one (attribute, mapping) pair required")

        # Build the chain
        current_symbology = None

        for level, (attribute, mapping) in enumerate(pairs):
            is_last = (level == len(pairs) - 1)

            if level == 0:
                # First level: use newSymbology with generated name
                level_name = f"{name}_Level{level}"
                current_symbology = self.newSymbology(
                    attribute, mapping,
                    name=level_name,
                    visible_in_menu=False,  # Hide intermediate levels
                    auto_display=False  # Don't auto-display Level 0; let the final symbology handle it
                )
            else:
                # Subsequent levels: extend from previous
                level_name = name if is_last else f"{name}_Level{level}"
                level_visible = visible_in_menu if is_last else False

                current_symbology = self.extendSymbology(
                    parent_symbology=current_symbology,
                    attribute=attribute,
                    value_aspects=mapping,
                    name=level_name,
                    visible_in_menu=level_visible
                )

        return current_symbology

    def buildSymbologyChain(self, chain_spec, parent_name=None):
        """
        Build a chain of extended symbologies with simplified syntax.

        Creates a linear hierarchy of symbologies where each extends the previous one.
        Much simpler than calling newSymbology() + extendSymbology() multiple times.

        Args:
            chain_spec (list): List of tuples, each defining one level:
                - (attribute, value_aspects, name, visible_in_menu)
                - Example: [
                    ("landUse", {"grass": Qt.green, ...}, "LandUse_Base", False),
                    ("Protection", {SGAspect(...), ...}, "LandUse_Protected", True),
                    ("Accessibility", {...}, "LandUse_Protected_Accessible", False)
                  ]
            parent_name (str, optional): For multi-chain building, the name of parent symbology
                                        from a previous chain to extend from

        Returns:
            list: The created symbologies in order (for potential further chaining)

        Example:
            # Simple linear chain
            Cell.buildSymbologyChain([
                ("landUse", {...}, "LandUse_Base", False),
                ("Protection", {...}, "LandUse_Protected", True),
            ])

            # Multi-chain with cross-linking
            Cell.buildSymbologyChain([
                ("landUse", {...}, "LandUse_Base", False),
                ("Protection", {...}, "LandUse_Protected", True),
            ])
            Cell.buildSymbologyChain([
                ("Accessibility", {...}, "LandUse_Protected_Accessible", False),
            ], parent_name="LandUse_Protected")
        """
        created_symbologies = []
        parent_symbology = None

        # If starting from an existing parent, find it
        if parent_name:
            if parent_name in self.model.symbologies:
                parent_symbology = self.model.symbologies[parent_name]
            else:
                raise ValueError(f"Parent symbology '{parent_name}' not found in model")

        # Build each level in the chain
        for i, spec in enumerate(chain_spec):
            attribute, value_aspects, name, visible_in_menu = spec[:4]

            if i == 0 and parent_symbology is None:
                # First in chain and no parent: use newSymbology()
                symbology = self.newSymbology(
                    attribute, value_aspects,
                    name=name,
                    visible_in_menu=visible_in_menu
                )
            else:
                # Use parent from previous level or provided parent
                if parent_symbology is None and i > 0:
                    parent_symbology = created_symbologies[-1]

                symbology = self.extendSymbology(
                    parent_symbology=parent_symbology,
                    attribute=attribute,
                    value_aspects=value_aspects,
                    name=name,
                    visible_in_menu=visible_in_menu
                )

            created_symbologies.append(symbology)
            parent_symbology = symbology  # Next level extends this one

        return created_symbologies

    def extendSymbology(self, parent_symbology, attribute, value_aspects=None, name=None, visible_in_menu=True, **shared_aspect):
        """
        Extend an existing symbology to create a child symbology in a hierarchy.

        The new symbology inherits visual properties from the parent and adds/overrides
        with its own mapping. When resolving, child properties override parent properties.

        Args:
            parent_symbology (SGSymbology): The parent symbology to extend
            attribute (str): New attribute this level applies to
            value_aspects (dict): {value: SGAspect} for this level's visual properties
            name (str): Name of the extended symbology (required, must be unique)
            visible_in_menu (bool): Whether to show in menu (default True; set False for intermediate construction)
            **shared_aspect: SGAspect properties applied to all values in mapping

        Returns:
            SGSymbology: The created extended symbology (already registered with model)

        Example:
            base = Cell.newSymbology("landUse", {...}, name="LandUse")
            extended = Cell.extendSymbology(base, "ProtectionLevel", {...}, name="LandUse_Protected")
        """
        if name is None:
            raise ValueError("name parameter is required for extendSymbology()")

        # Create extended symbology using parent's extend() method
        new_sym = parent_symbology.extend(name, value_aspects, visible_in_menu=visible_in_menu)

        # Register it like newSymbology() does
        symbology_key = f"{name}_{self.name}"

        if symbology_key not in self.model.symbologies:
            self.model.symbologies[symbology_key] = new_sym

        if name not in self.model.symbologies:
            self.model.symbologies[name] = new_sym

        # Register attribute mapping
        if name not in self.model.symbology_to_attribute:
            self.model.symbology_to_attribute[name] = attribute

        # Auto-create or update group
        if name not in self.model.symbology_groups:
            self.model.symbology_groups[name] = SGSymbologyGroup(name)

        group = self.model.symbology_groups[name]
        group.add_symbology(self.name, new_sym)

        # Register in menu bar (only if visible_in_menu=True)
        if visible_in_menu:
            self.model._addOrUpdateGroupMenuItem(name)
            self.model.addEntTypeSymbologyinMenuBar(self, name, isBorder=False)

        # Auto-display first symbology for this attribute (same logic as newSymbology)
        if attribute not in self._first_symbology_by_attribute:
            self._first_symbology_by_attribute[attribute] = name
            current_active = self.model.active_symbologies_by_type.get(self.name, [])
            if not current_active:
                self.displaySymbology(name)
            else:
                self.model._addActiveSymbologies(self.name, name)

        return new_sym

    def newSymbologyRule(self, attribute, rule_function, name=None, visible_in_menu=True):
        """
        Create a rule-based symbology using a custom function.

        Use this for complex logic that evaluates multiple attributes to determine appearance.
        The rule function receives the entity and returns a complete SGAspect.

        Args:
            attribute (str): Primary attribute name (e.g., 'temperature')
                           - Used for naming the symbology if name is not provided
                           - Can evaluate multiple attributes inside the rule function
            rule_function (callable): Function that determines appearance
                                    - Signature: rule_function(entity) → SGAspect
                                    - Receives the entity instance as parameter
                                    - Can access any entity attributes via entity.value('attr_name')
                                    - Must return a complete SGAspect object
            name (str, optional): Symbology name
                                - If None: auto-derived from attribute
                                - If provided: use explicitly

        Returns:
            SGSymbology: The created symbology object

        Example:
            # Create rule-based symbology for temperature + humidity conditions
            def climate_rule(entity):
                temp = entity.value("temperature")
                humidity = entity.value("humidity")

                if temp > 30 and humidity < 50:
                    return SGAspect(background_color="red", border_color="darkred")
                elif temp > 30 and humidity >= 50:
                    return SGAspect(background_color="orange", border_color="darkorange")
                else:
                    return SGAspect(background_color="lightblue", border_color="darkblue")

            Cells.newSymbologyRule(
                "temperature",
                climate_rule,
                name="ClimateConditions"
            )
        """
        # Auto-derive name if not provided
        auto_derived = False
        if name is None:
            name = self._capitalize_attribute_name(attribute)
            auto_derived = True

        # Check for conflict
        if auto_derived and name in self._auto_derived_symbologies:
            raise ValueError(
                f"Cannot create 2nd symbology with auto-derived name '{name}' in {self.name}. "
                f"Use name= parameter for explicit name. Example: newSymbologyRule(..., name='{name}Alternate')"
            )

        if auto_derived:
            self._auto_derived_symbologies.add(name)

        # Wrap rule function to apply default symbology inheritance
        # Merge defaults from ALL attributes, not just the current one
        if self._default_symbology_by_attribute:
            original_rule = rule_function
            def wrapped_rule(entity):
                # Start with merged defaults from all attributes
                merged_aspect = SGAspect()

                # Resolve and merge ALL default symbologies for this entity
                for def_attribute, default_mapping_or_aspect in self._default_symbology_by_attribute.items():
                    entity_value = entity.getValue(def_attribute) if hasattr(entity, 'getValue') else None

                    if isinstance(default_mapping_or_aspect, dict):
                        # Mapping: find aspect for this value
                        if entity_value in default_mapping_or_aspect:
                            default_aspect = default_mapping_or_aspect[entity_value]
                            if isinstance(default_aspect, SGAspect):
                                # Merge default into result
                                for attr_name in dir(default_aspect):
                                    if not attr_name.startswith('_') and not callable(getattr(default_aspect, attr_name)):
                                        val = getattr(default_aspect, attr_name)
                                        if val is not None and getattr(merged_aspect, attr_name, None) is None:
                                            setattr(merged_aspect, attr_name, val)
                    elif isinstance(default_mapping_or_aspect, SGAspect):
                        # Fixed aspect: apply to all
                        for attr_name in dir(default_mapping_or_aspect):
                            if not attr_name.startswith('_') and not callable(getattr(default_mapping_or_aspect, attr_name)):
                                val = getattr(default_mapping_or_aspect, attr_name)
                                if val is not None and getattr(merged_aspect, attr_name, None) is None:
                                    setattr(merged_aspect, attr_name, val)

                # Now merge with rule result (rule overrides defaults)
                rule_aspect = original_rule(entity)
                if rule_aspect is not None:
                    # Rule properties ALWAYS override defaults (even if None in merged)
                    for attr_name in dir(rule_aspect):
                        if not attr_name.startswith('_') and not callable(getattr(rule_aspect, attr_name)):
                            val = getattr(rule_aspect, attr_name)
                            # Always apply rule properties, they have priority
                            setattr(merged_aspect, attr_name, val)

                return merged_aspect

            final_rule = wrapped_rule
        else:
            final_rule = rule_function

        # Create unique symbology for this type with rule function
        symbology_key = f"{name}_{self.name}"

        if symbology_key not in self.model.symbologies:
            # Create symbology with rule_function (no mapping for rule-based)
            symbology = SGSymbology(name, mapping=None, rule_function=final_rule)
        else:
            symbology = self.model.symbologies[symbology_key]

        # Set visibility flag
        symbology.visible_in_menu = visible_in_menu

        # Register with model (common for all symbology types)
        self._registerSymbologyWithModel(symbology, attribute, name, symbology_key)

        # Mark as rule-based symbology (not gradient, not classification)
        symbology.is_gradient = False
        symbology.is_classification = False

        return symbology



    # ============================================================================
    # DELETE METHODS
    # ============================================================================
    def __MODELER_METHODS__DELETE__(self):
        pass    
    
    def deleteAllEntities(self):
        """
        Delete all entities of the entity type.
        """
        for ent in self.entities[:]:
            self.deleteEntity(ent)
    # ============================================================================
    # GET/NB METHODS
    # ============================================================================
    def __MODELER_METHODS__GET__(self):
        pass

    def getEntity(self, x, y=None):
        """
        Return an entity identified by its id or its coordinates on a grid
        arg:
            id (int): id of the entity
        Alternativly, can return an entity identified by its if or coordinates on a grid 
             x (int): column number
            y (int):  row number
        """
        if isinstance(y, int):
            if x < 1 or y < 1 : return None
            aId= self.cellIdFromCoords(x,y)
        else:
            aId=x
        return next(filter(lambda ent: ent.id==aId, self.entities),None)

    def getEntities(self, condition=None):
        """
        Get all entities, optionally filtered by a condition.
        
        Args:
            condition (callable, optional): Function that takes an entity and returns True if it should be included
            
        Returns:
            list: List of entities matching the condition, or all entities if condition is None
        """
        if condition is None: return self.entities[:]
        return [ent for ent in self.entities if condition(ent)]

    def getEntities_withValue(self, att, val):
        """
        Get all entities that have a specific attribute value.
        
        Args:
            att (str): Attribute name
            val: Value to match
            
        Returns:
            list: List of entities with the specified attribute value
        """
        return list(filter(lambda ent: ent.value(att)==val, self.entities))

    def getEntities_withValueNot(self, att, val):
        """
        Get all entities that do not have a specific attribute value.
        
        Args:
            att (str): Attribute name
            val: Value to exclude
            
        Returns:
            list: List of entities without the specified attribute value
        """
        return list(filter(lambda ent: ent.value(att)!=val, self.entities))

    def getRandomEntity(self, condition=None, listOfEntitiesToPickFrom=None):
        """
        Return a random entity from the available entities.
        
        Args:
            condition (callable, optional): Function that takes an entity and returns True if it should be considered
            listOfEntitiesToPickFrom (list, optional): Specific list of entities to pick from
            
        Returns:
            Entity or False: A random entity if available, False if no entities match
        """
        if listOfEntitiesToPickFrom == None:
            listOfEntitiesToPickFrom = self.entities
        if condition == None:
            listOfEntities = listOfEntitiesToPickFrom
        else:
            listOfEntities = [ent for ent in listOfEntitiesToPickFrom if condition(ent)]
        
        return random.choice(listOfEntities) if len(listOfEntities) > 0 else False

    def getRandomEntity_withValue(self, att, val, condition=None):
        """
        Return a random entity that has a specific attribute value.
        
        Args:
            att (str): Attribute name
            val: Value to match
            condition (callable, optional): Additional condition function
            
        Returns:
            Entity or False: A random entity with the specified value, False if none found
        """
        return self.getRandomEntity(condition=condition, listOfEntitiesToPickFrom=self.getEntities_withValue(att, val))

    def getRandomEntity_withValueNot(self, att, val, condition=None):
        """
        Return a random entity that does not have a specific attribute value.
        
        Args:
            att (str): Attribute name
            val: Value to exclude
            condition (callable, optional): Additional condition function
            
        Returns:
            Entity or False: A random entity without the specified value, False if none found
        """
        return self.getRandomEntity(condition=condition, listOfEntitiesToPickFrom=self.getEntities_withValueNot(att, val))

    def getRandomEntities(self, aNumber, condition=None, listOfEntitiesToPickFrom=None):
        """
        Return a specified number of random entities.
        
        Args:
            aNumber (int): Number of entities to return
            condition (callable, optional): Function that takes an entity and returns True if it should be considered
            listOfEntitiesToPickFrom (list, optional): Specific list of entities to pick from
            
        Returns:
            list: List of random entities (may be fewer than requested if not enough entities match)
        """
        if listOfEntitiesToPickFrom == None:
            listOfEntitiesToPickFrom = self.entities
        if condition == None:
            listOfEntities = listOfEntitiesToPickFrom
        else:
            listOfEntities = [ent for ent in listOfEntitiesToPickFrom if condition(ent)]
        
        return random.sample(listOfEntities, min(aNumber,len(listOfEntities))) if len(listOfEntities) > 0 else []

    def getRandomEntities_withValue(self, aNumber, att, val, condition=None):
        """
        Return a specified number of random entities that have a specific attribute value.
        
        Args:
            aNumber (int): Number of entities to return
            att (str): Attribute name
            val: Value to match
            condition (callable, optional): Additional condition function
            
        Returns:
            list: List of random entities with the specified value
        """
        return self.getRandomEntities(aNumber, condition=condition, listOfEntitiesToPickFrom=self.getEntities_withValue(att, val))

    def getRandomEntities_withValueNot(self, aNumber, att, val, condition=None):
        """
        Return a specified number of random entities that do not have a specific attribute value.
        
        Args:
            aNumber (int): Number of entities to return
            att (str): Attribute name
            val: Value to exclude
            condition (callable, optional): Additional condition function
            
        Returns:
            list: List of random entities without the specified value
        """
        return self.getRandomEntities(aNumber, condition=condition, listOfEntitiesToPickFrom=self.getEntities_withValueNot(att, val))

    # ============================================================================
    # DO/DISPLAY METHODS
    # ============================================================================
    def __MODELER_METHODS__DO_DISPLAY__(self):
        pass
    
    def displaySymbology(self, symbology_name):
        """
        Display a symbology (set it as active and update visual display).

        Args:
            symbology_name (str): Name of the symbology to display
        """
        if symbology_name in self.model.symbologies:
            # 1. Activate the symbology (tells system to display it)
            self.model._setActiveSymbologies(self.name, symbology_name)

            # 2. Update menu: check the corresponding radio button if it exists
            key = (self.name, symbology_name)
            if key in self.model.symbology_type_menu_items:
                action = self.model.symbology_type_menu_items[key]
                action.setChecked(True)
                # Update tracking
                if not hasattr(self.model, '_last_selected_symbology_by_type'):
                    self.model._last_selected_symbology_by_type = {}
                self.model._last_selected_symbology_by_type[self.name] = symbology_name

            # 3. Redraw the grid to apply the symbology visually
            self.model.update()

                
    def displayTooltip(self, type=None):    
        """
        Method to control the display of entity tooltips
        
        Args:
            type (str): Type of tooltip to display
                - None: Default - no tooltip displayed
                - 'coords': Display coordinates (x, y)
                - 'id': Display entity ID
                - 'none': Explicitly disable tooltip
                - Any custom tooltip name defined via setTooltip(): Display custom tooltip
        """
        if type is None or type == 'none':
            # Default or explicitly, no tooltip
            for entity in self.entities:
                if hasattr(entity, 'view') and entity.view:
                    entity.view.setToolTip('')
        elif type == 'coords':
            for entity in self.entities:
                if hasattr(entity, 'view') and entity.view:
                    entity.view.setToolTip(f'{entity.getCoords()}')
        elif type == 'id':
            for entity in self.entities:
                if hasattr(entity, 'view') and entity.view:
                    entity.view.setToolTip(f'ID: {entity.getId()}')
        elif type in self.customTooltips:
            # Handle custom tooltip defined by modeler
            tooltipValue = self.customTooltips[type]
            for entity in self.entities:
                if hasattr(entity, 'view') and entity.view:
                    try:
                        if callable(tooltipValue):
                            # Callable: function that takes entity and returns text
                            tooltipText = tooltipValue(entity)
                        elif isinstance(tooltipValue, str):
                            # String: check if it's an attribute name or static text
                            if entity.hasAttribute(tooltipValue):
                                # It's an attribute name
                                tooltipText = str(entity.value(tooltipValue))
                            else:
                                # It's static text
                                tooltipText = tooltipValue
                        else:
                            # Any other value: convert to string
                            tooltipText = str(tooltipValue)
                        entity.view.setToolTip(tooltipText)
                    except Exception as e:
                        # Fallback to coordinates if custom tooltip fails
                        entity.view.setToolTip(f'({entity.xCoord}, {entity.yCoord})')
        else:
            # For any other unrecognized type, no tooltip
            for entity in self.entities:
                if hasattr(entity, 'view') and entity.view:
                    entity.view.setToolTip('')

    
    def displayAttributeValueInContextualMenu(self, aAttribut, label=None):
        """
        Set an attribute to be displayed in the contextual menu.
        
        Args:
            aAttribut (str): Name of the attribute to display
            label (str, optional): Custom label for the attribute (defaults to attribute name)
       
        """

        aDict={}
        aDict['att']=aAttribut
        aDict['label']= (label if label is not None else (aAttribut + "="))
        self.attributesToDisplayInContextualMenu.append(aDict)



    # ============================================================================
    # METRIC METHODS
    # ============================================================================
    def __MODELER_METHODS__NB_METRICS__(self):
        pass

    def nbOfEntities(self):
        """
        Get the total number of entities in this definition.
        
        Returns:
            int: Total number of entities
        """
        return len(self.getEntities())

    def nb_withValue(self, att, value):
        """
        Get the number of entities that have a specific attribute value.
        
        Args:
            att (str): Attribute name
            value: Value to count
            
        Returns:
            int: Number of entities with the specified value
        """
        return len(self.getEntities_withValue(att, value))

   
    def metricOnEntities(self, metric, attribute, value=None):
        """
        Get metrics for all entities.
        Args:
            metric (str): The metric to use for statistical evaluation. Possible values include:
                - 'sumAtt': Sum of the specified attribute values.
                - 'avgAtt': Average of the specified attribute values.
                - 'minAtt': Minimum value of the specified attribute.
                - 'maxAtt': Maximum value of the specified attribute.
                - 'nbWithLess': Count of entities with attribute values less than the specified value.
                - 'nbWithMore': Count of entities with attribute values greater than the specified value.
                - 'nbEqualTo': Count of entities with attribute values equal to the specified value.
            attribute (str): The attribute to evaluate.
            value (optional): The value to compare against for certain metrics.
        Returns:
            float or int: The calculated metric for all entities.
        """
        return SGIndicator.metricOn(self.getEntities(), metric, attribute, value)

    def metricOnEntitiesWithValue(self, attributeForSelection, valueForSelection, metric, attribute, value=None):
        """
        Get metrics for entities that have a specific attribute value.

        Args:
            attributeForSelection (str): The attribute used to filter entities for selection.
            valueForSelection: The value that the specified attribute must match for the entities to be included.
            metric (str): The metric to use for statistical evaluation. Possible values include:
                - 'sumAtt': Sum of the specified attribute values.
                - 'avgAtt': Average of the specified attribute values.
                - 'minAtt': Minimum value of the specified attribute.
                - 'maxAtt': Maximum value of the specified attribute.
                - 'nbWithLess': Count of entities with attribute values less than the specified value.
                - 'nbWithMore': Count of entities with attribute values greater than the specified value.
                - 'nbEqualTo': Count of entities with attribute values equal to the specified value.
            attribute (str): The attribute to evaluate.
            value: The value to compare against.
        Returns:
            float or int: The calculated metric for entities with the specified value.
        """
        entities_with_value = self.getEntities_withValue(attributeForSelection, valueForSelection)
        return SGIndicator.metricOn(entities_with_value, metric, attribute, value)

    def metricOnEntitiesWithValueNot(self, attributeForSelection, valueForSelection, metric, attribute, value=None):
        """
        Get metrics for entities that do not have a specific attribute value.
        Args:
            attributeForSelection (str): The attribute used to filter entities for selection.
            valueForSelection: The value that the specified attribute must not match for the entities to be included.
            metric (str): The metric to use for statistical evaluation. Possible values include:
                - 'sumAtt': Sum of the specified attribute values.
                - 'avgAtt': Average of the specified attribute values.
                - 'minAtt': Minimum value of the specified attribute.
                - 'maxAtt': Maximum value of the specified attribute.
                - 'nbWithLess': Count of entities with attribute values less than the specified value.
                - 'nbWithMore': Count of entities with attribute values greater than the specified value.
                - 'nbEqualTo': Count of entities with attribute values equal to the specified value.
            attribute (str): The attribute to evaluate.
            value: The value to compare against.
        Returns:
            float or int: The calculated metric for entities without the specified value.
        """
        entities_with_value_not = self.getEntities_withValueNot(attributeForSelection, valueForSelection)
        return SGIndicator.metricOn(entities_with_value_not, metric, attribute, value)

    # ============================================================================
    # SPECIALIZED CLASSES
    # ============================================================================

# Définition de SGCellType
class SGCellType(SGEntityType):
    def __init__(self, grid, shape, defaultsize, entDefAttributesAndValues, name='Cell',  defaultColor=Qt.white, defaultImage=None):
        super().__init__(grid.model, name, shape, defaultsize, entDefAttributesAndValues, defaultColor)
        # Type identification attribute
        from mainClasses.SGGrid import SGGrid
        self.isCellType = True
        self.grid: 'SGGrid' = grid
        self.deletedCells = []
        self.defaultImage = defaultImage


    def newCellWithModelView(self, x, y):
        """
        Create a new cell using Model-View architecture
        
        Args:
            x (int): Column position in grid (1-indexed)
            y (int): Row position in grid (1-indexed)
            
        Returns:
            tuple: (cell_model, cell_view) - The cell model and view pair
        """
        from mainClasses.SGEntityFactory import SGEntityFactory
        
        # Create cell using factory
        cell_model, cell_view = SGEntityFactory.newCellWithModelView(self, x, y)
        
        # Add to entities list (store the model)
        self.entities.append(cell_model)
        
        # Update watchers
        self.updateWatchersOnPop()
        self.updateWatchersOnAllAttributes()
        
        # In magnifier mode, don't show cell until it's positioned by _updatePositionsForViewport()
        # This prevents cells from appearing at 0,0 before being positioned
        if hasattr(self.grid, 'zoomMode') and self.grid.zoomMode == "magnifier":
            # Cell will be shown and positioned by _updatePositionsForViewport() in SGModel.newCellsOnGrid()
            pass
        else:
            # In resize mode, show the view immediately (it will be positioned by calculatePosition in paintEvent)
            cell_view.show()
        
        return cell_model, cell_view

    def reviveThisCell(self, aCell):
        self.entities.append(aCell)
        # Use the new setDisplay method to notify the view
        if hasattr(aCell, 'setDisplay'):
            aCell.setDisplay(True)
        else:
            # Fallback for old architecture
            aCell.isDisplay = True
        self.deletedCells.remove(aCell)
        self.updateWatchersOnPop()
        self.updateWatchersOnAllAttributes()
        aCell.update()

    def cellIdFromCoords(self, x, y):
        if x < 1 or y < 1:
            return None
        return x + (self.grid.columns * (y - 1))

    
     # ============================================================================
    # MODELER METHODS
    # ============================================================================
     # ============================================================================
    def __MODELER_METHODS__(self):
        pass
    # ============================================================================
    # NEW/ADD/SET METHODS
    # ============================================================================
    # ============================================================================
    # SET METHODS
    # ============================================================================
    def __MODELER_METHODS__SET__(self):
        pass
    

    def setCell(self, x, y, aAttribute, aValue):
        ent = self.getCell(x, y).setValue(aAttribute, aValue)
        return ent

    # ============================================================================
    # GET METHODS
    # ============================================================================
    def __MODELER_METHODS__GET__(self):
        pass
    
    def getCell(self, x, y=None) -> SGCell:
        """
        Retrieve a cell object from the grid.

        Args:
            x (int, tuple, list, or cell ID):
                - If int and `y` is provided: interpreted as the column index (1-indexed).
                - If tuple or list of two ints: interpreted as (column, row) coordinates (1-indexed).
                - If int and `y` is None: interpreted directly as a cell ID.
            y (int, optional):
                Row index (1-indexed). Only used if `x` is an int representing a column.

        Returns:
            object or None: The cell object if found within the grid boundaries, otherwise None.

        Notes:
            - Coordinates are 1-indexed: valid ranges are 1 ≤ x ≤ grid.columns and 1 ≤ y ≤ grid.rows.
            - If coordinates are outside this range, returns None.
            - Supports passing coordinates as a tuple or list: e.g. getCell((4, 2)).
        """
        # Allow passing coordinates as a tuple or list: getCell((col, row))
        if isinstance(x, (tuple, list)) and len(x) == 2 and y is None:
            x, y = x

        if isinstance(y, int):
            # Return None if outside the grid (1-indexed coordinates)
            if x < 1 or x > self.grid.columns or y < 1 or y > self.grid.rows:
                return None
            aId = self.cellIdFromCoords(x, y)
        else:
            # Here 'x' is treated as the cell ID directly
            aId = x

        return next((ent for ent in self.entities if ent.id == aId), None)

    # Return the cell at specified coordinates
    def getEntity(self, x, y=None) -> SGCell:
        """
        Get a single entity (cell) by coordinates.
        
        Args:
            x (int): X coordinate of the entity
            y (int, optional): Y coordinate of the entity. If None, x is treated as a cell ID string
            
        Returns:
            SGCell: The entity at the specified coordinates, or None if not found
        """
        return self.getCell(x, y)

    def getEmptyCells(self, condition=None) -> list[SGCell]:
        """
        Get all empty cells, optionally filtered by a condition.
        
        Args:
            condition (callable, optional): Function that takes a cell and returns True if it should be included.
                The condition is applied in addition to the empty check.
        
        Returns:
            list[SGCell]: List of empty cells matching the condition, or all empty cells if condition is None
        """
        empty_cells = [cell for cell in self.entities if cell.isEmpty()]
        if condition is None:
            return empty_cells
        return [cell for cell in empty_cells if condition(cell)]
    
    def getEmptyCell(self, condition=None) -> SGCell:
        """
        Get the first empty cell found, optionally filtered by a condition.
        
        Args:
            condition (callable, optional): Function that takes a cell and returns True if it should be included.
                The condition is applied in addition to the empty check.
        
        Returns:
            SGCell or None: The first empty cell matching the condition, or None if no empty cell is found
        """
        for cell in self.entities:
            if cell.isEmpty():
                if condition is None or condition(cell):
                    return cell
        return None
    
    def getEntities_withRow(self, aRowNumber, condition=None):
        """
        Get all entities (cells) in a specific row.
        
        Args:
            aRowNumber (int): Row number to retrieve entities from
            condition (callable, optional): A function that takes a cell and returns True 
                if the cell should be included. If None, all cells in the row are returned.
            
        Returns:
            list[SGCell]: List of entities in the specified row, optionally filtered by condition.
        
        Examples:
            # Get all cells in row 5
            cells = cellDef.getEntities_withRow(5)
            
            # Get only cells with tiles in row 5
            cells_with_tiles = cellDef.getEntities_withRow(5, condition=lambda c: c.hasTile())
        """
        row_cells = self.grid.getCells_withRow(aRowNumber)
        
        if condition is None:
            return row_cells
        else:
            return [aCell for aCell in row_cells if condition(aCell)]

    def getEntities_withColumn(self, aColumnNumber, condition=None):
        """
        Get all entities (cells) in a specific column.
        
        Args:
            aColumnNumber (int): Column number to retrieve entities from
            condition (callable, optional): A function that takes a cell and returns True 
                if the cell should be included. If None, all cells in the column are returned.
            
        Returns:
            list[SGCell]: List of entities in the specified column, optionally filtered by condition.
        
        Examples:
            # Get all cells in column 3
            cells = cellDef.getEntities_withColumn(3)
            
            # Get only cells with tiles in column 3
            cells_with_tiles = cellDef.getEntities_withColumn(3, condition=lambda c: c.hasTile())
        """
        column_cells = self.grid.getCells_withColumn(aColumnNumber)
        
        if condition is None:
            return column_cells
        else:
            return [aCell for aCell in column_cells if condition(aCell)]


    def getRandomEntity(self, condition=None, listOfEntitiesToPickFrom=None) -> SGCell:
        """
        Return a random cell from this grid.
        
        Args:
            condition (callable, optional): Condition function to filter cells (signature: condition(cell))
            listOfEntitiesToPickFrom (list, optional): Specific list of entities to pick from
            
        Returns:
            SGCell: A random cell from the grid, or False if no cells found
        """
        return super().getRandomEntity(condition=condition, listOfEntitiesToPickFrom=listOfEntitiesToPickFrom)

    # ============================================================================
    # DELETE METHODS
    # ============================================================================
    def __MODELER_METHODS__DELETE__(self):
        pass

    def deleteEntity(self, aCell):
        """
        Delete a given cell
        args:
            aCell (instance): the cell to de deleted
        """
        if len(aCell.agents) !=0:
            aCell.deleteAllAgents()
        self.deletedCells.append(aCell)
        # Use the new setDisplay method to notify the view
        if hasattr(aCell, 'setDisplay'):
            aCell.setDisplay(False)
        else:
            # Fallback for old architecture
            aCell.isDisplay = False
        self.entities.remove(aCell)
        self.updateWatchersOnPop()
        self.updateWatchersOnAllAttributes()
        aCell.update()


    # ============================================================================
    # DO/DISPLAY METHODS
    # ============================================================================
    def __MODELER_METHODS__DO_DISPLAY__(self):
        pass
    
    def setLayoutOrder(self, order):
        """
        Set the layoutOrder for the grid (gameSpace) of this cellDef in Enhanced Grid Layout.
        
        Args:
            order (int or str): The layout order value. Use None for auto-assignment.
                               Use "manual_position" for manually positioned gameSpaces.
        
        Example:
            grid.setLayoutOrder(1)  # Set grid as first in layout
            legend.setLayoutOrder(3)  # Set legend as third in layout
            dashboard.setLayoutOrder(None)  # Reset to auto-assignment
        """
        self.grid.setLayoutOrder(order)


# ********************************************************    


class SGAgentType(SGEntityType):
    def __init__(self, sgModel, name, shape, defaultsize, entDefAttributesAndValues, defaultColor=Qt.black, locationInEntity="random", defaultImage=None, popupImage=None, stackOffset=None, stackCounter=None):
        super().__init__(sgModel, name, shape, defaultsize, entDefAttributesAndValues, defaultColor)
        # Type identification attribute
        self.isAgentType = True
        self.locationInEntity = locationInEntity
        self.defaultImage = defaultImage
        self.popupImage = popupImage
        self.stackOffset = stackOffset
        self.stackCounter = stackCounter

    # ===================NEW/ADD/SET METHODS DEVELOPER METHODS==============================================  
    def newAgentOnCellWithModelView(self, aCell, attributesAndValues=None, image=None, popupImage=None):
        """
        Create a new agent using Model-View architecture
        
        Args:
            aCell: The cell where the agent will be placed
            attributesAndValues: Initial attributes and values
            image: Default image for the agent
            popupImage: Popup image for the agent
            
        Returns:
            tuple: (agent_model, agent_view) - The agent model and view pair
        """
        if aCell == None: 
            return None
            
        from mainClasses.SGEntityFactory import SGEntityFactory
        
        # Create agent using factory
        agent_model, agent_view = SGEntityFactory.newAgentWithModelView(
            self, aCell, attributesAndValues, image, popupImage
        )
        
        # Add to entities list (store the model)
        self.entities.append(agent_model)
        
        # Update watchers
        self.updateWatchersOnPop()
        self.updateWatchersOnAllAttributes()
        
        # Get grid reference for magnifier mode check
        grid = None
        if hasattr(aCell, 'grid'):
            grid = aCell.grid
        
        # Update zoom if in magnifier mode (must be done before updatePositionInEntity)
        if grid and hasattr(grid, 'zoomMode') and grid.zoomMode == "magnifier" and hasattr(grid, 'zoom'):
            agent_model.updateZoom(grid.zoom)
        
        # Position and show the agent
        agent_view.updatePositionInEntity()
        agent_view.show()
        
        # Apply clipping if in magnifier mode
        if grid and hasattr(grid, 'zoomMode') and grid.zoomMode == "magnifier":
            agent_x = agent_view.xCoord
            agent_y = agent_view.yCoord
            agent_size = agent_model.size  # Read from model (view.size property reads from model)
            grid._clipEntityToVisibleArea(agent_view, agent_x, agent_y, agent_size)
        
        return agent_model, agent_view
    
    # ============================================================================
    # MODELER METHODS
    # ============================================================================
    def __MODELER_METHODS__(self):
        pass
    # ============================================================================
    # NEW/ADD/SET METHODS
    # ============================================================================
    def __MODELER_METHODS__NEW__(self):
        pass

    def newAgentOnCell(self, aCell, attributesAndValues=None, image=None, popupImage=None) -> SGAgent:
        """
        Create a new agent on a specific cell.
        
        Args:
            aCell (SGCell): Cell where the agent will be placed
            attributesAndValues (dict, optional): Initial attributes and values for the agent
            image (str, optional): Image path for the agent
            popupImage (str, optional): Popup image path for the agent
            
        Returns:
            SGAgent: The created agent model, or None if creation failed
        """
        if aCell == None:
            return None

        # Utiliser la méthode Model-View
        result = self.newAgentOnCellWithModelView(aCell, attributesAndValues, image, popupImage)

        if result is None:
            return None

        # Extraire seulement le modèle du tuple
        agent_model, agent_view = result

        # Retourner seulement l'agent pour les modelers
        return agent_model


    def newAgentsOnCell(self, nbAgents, aCell, attributesAndValues=None):
        """
        Create a specific number of new Agents of a given type on a specific cell.
        
        Args:
            nbAgents (int): Number of agents to create
            aCell (SGCell): Cell where the agents will be placed
            attributesAndValues (dict, optional): Initial attributes and values for the agents
            
        Returns:
            None: Agents are created and added to the agentType
        """
        for n in range(nbAgents):
            self.newAgentOnCell(aCell, attributesAndValues)
    
    def newAgentAtCoords(self, cellDef_or_grid=None, x=None, y=None, attributesAndValues=None,image=None,popupImage=None) -> SGAgent:
        """
        Create a new Agent of a given type.

        Args:
            cellDef_or_grid (instance) : the cellDef or grid you want your agent in. If its None, the first cellDef and grid will be used
            x (int) : Column position in grid (Default=Random)
            y (int) : Row position in grid (Default=Random)
        Flexible calling patterns (backward compatible):
            - newAgentAtCoords(x, y, ...)
            - newAgentAtCoords((x, y), ...)
            - newAgentAtCoords(cellDef_or_grid, x, y, ...)
        Return:
            a agent
        """
        # Normalize arguments to support calls like newAgentAtCoords(3,3) or newAgentAtCoords((3,3))
        if isinstance(cellDef_or_grid, (tuple, list)) and len(cellDef_or_grid) == 2 and x is None and y is None:
            x, y = int(cellDef_or_grid[0]), int(cellDef_or_grid[1])
            cellDef_or_grid = None
        elif isinstance(cellDef_or_grid, int) and isinstance(x, int) and y is None:
            # Called as newAgentAtCoords(x, y, ...)
            x, y = cellDef_or_grid, x
            cellDef_or_grid = None
        elif isinstance(x, (tuple, list)) and len(x) == 2 and y is None:
            # Called as newAgentAtCoords(cellDef_or_grid, (x, y), ...)
            x, y = int(x[0]), int(x[1])

        # Normalize argument cellDef_or_grid to support calls like newAgentAtCoords(Cell,3,3) or newAgentAtCoords(3,3) or newAgentAtCoords(aGrid,3,3)
        if not cellDef_or_grid:
            aCellDef = first_value(self.model.cellTypes,None)
        else: 
            aCellDef = self.model.getCellType(cellDef_or_grid)
        if aCellDef == None : return
        aGrid = self.model.getGrid(aCellDef)


        if x == None: x = random.randint(1, aGrid.columns)
        if y == None: y = random.randint(1, aGrid.rows)
        locationCell = aCellDef.getCell(x, y)
        return self.newAgentOnCell(locationCell, attributesAndValues,image,popupImage)
     

    def newAgentsAtCoords(self, nbAgents, cellDef_or_grid=None, x=None, y=None, attributesAndValues=None):
        """
        Create a specific number of new Agents of a given type.

        Args:
            nbAgents (int): number of Agents
            cellDef_or_grid (instance, optional): the cellDef or grid you want your agent in. If None, the first cellDef/grid is used
            x (int, optional): Column position in grid (1..columns)
            y (int, optional): Row position in grid (1..rows)
            attributesAndValues (dict, optional): mapping of attribute names to values (or callables)
        Flexible calling patterns (backward compatible):
            - newAgentsAtCoords(7)
            - newAgentsAtCoords(7, {"health":"good"})
            - newAgentsAtCoords(7, 3, 3)
            - newAgentsAtCoords(7, (3, 3))
            - newAgentsAtCoords(7, cellDef_or_grid, 3, 3)
            - newAgentsAtCoords(7, cellDef_or_grid, (3, 3))
            - newAgentsAtCoords(7, 3, 3, {"health":"good"})
            - newAgentsAtCoords(7, cellDef_or_grid, 3, 3, {"health":"good"})
        Return:
            agents
        """
        # Normalize attributes dict as second positional arg
        if isinstance(cellDef_or_grid, dict) and attributesAndValues is None and x is None and y is None:
            attributesAndValues = cellDef_or_grid
            cellDef_or_grid = None
        # Normalize coordinate tuple passed as second arg
        if isinstance(cellDef_or_grid, (tuple, list)) and len(cellDef_or_grid) == 2 and x is None and y is None:
            x, y = int(cellDef_or_grid[0]), int(cellDef_or_grid[1])
            cellDef_or_grid = None
        # Normalize when called as newAgentsAtCoords(7, x, y, ...)
        if isinstance(cellDef_or_grid, int) and isinstance(x, int) and y is None:
            x, y = cellDef_or_grid, x
            cellDef_or_grid = None
        # Normalize when coordinates are provided as a tuple in x
        if isinstance(x, (tuple, list)) and len(x) == 2 and y is None:
            x, y = int(x[0]), int(x[1])
        
        for n in range(nbAgents):
            self.newAgentAtCoords(cellDef_or_grid, x, y, attributesAndValues)

    def newAgentAtRandom(self, cellDef_or_grid=None, attributesAndValues=None,condition=None) -> SGAgent:
        """
        Create a new Agent of a given type and place it on a random cell.
        Args:
            cellDef_or_grid (instance): the cellDef or grid you want your agent in. If its None, the first cellDef and grid will be used
            attributesAndValues (dict, optional): mapping of attribute names to values (or callables)
        Flexible calling patterns (backward compatible):
            - newAgentAtRandom()
            - newAgentAtRandom({"health":"good"})
            - newAgentAtRandom(cellDef_or_grid)
            - newAgentAtRandom(cellDef_or_grid, {"health":"good"})
        Return:
            a agent
            """
        # Normalize dict passed as first arg
        if isinstance(cellDef_or_grid, dict) and attributesAndValues is None:
            attributesAndValues = cellDef_or_grid
            cellDef_or_grid = None
        # Normalize argument cellDef_or_grid to support calls like newAgentAtRandom(Cell) or newAgentAtRandom() or newAgentAtRandom(aGrid)
        if not cellDef_or_grid:
            aCellDef = first_value(self.model.cellTypes,None)
        else: 
            aCellDef = self.model.getCellType(cellDef_or_grid)
        if aCellDef == None : return

        locationCell=aCellDef.getRandomEntity(condition=condition)
        return self.newAgentOnCell(locationCell, attributesAndValues)


    def newAgentsAtRandom(self, aNumber, cellDef_or_grid=None, attributesAndValues=None,condition=None):
        """
        Create a number of Agents of a given type and place them on random cells.
        Args:
            aNumber(int) : number of agents to be created
            cellDef_or_grid (instance) : the cellDef or grid you want your agent in. If its None, the first cellDef and grid will be used
            attributesAndValues (dict, optional): mapping of attribute names to values (or callables)
        Flexible calling patterns (backward compatible):
            - newAgentsAtRandom(7)
            - newAgentsAtRandom(7, {"health":"good", "hunger":"bad"})
            - newAgentsAtRandom(7, cellDef_or_grid)
            - newAgentsAtRandom(7, cellDef_or_grid, attributesAndValues)
        Return:
            a list of agents
            """ 
        
        # Normalize arguments to support calls like newAgentsAtRandom(7) or newAgentsAtRandom(7, {..})
        if isinstance(cellDef_or_grid, dict) and attributesAndValues is None:
            attributesAndValues = cellDef_or_grid
            cellDef_or_grid = None
            
        # Normalize argument cellDef_or_grid to support calls like newAgentAtRandom(Cell) or newAgentAtRandom() or newAgentAtRandom(aGrid)
        if not cellDef_or_grid:
            aCellDef = first_value(self.model.cellTypes,None)
        else: 
            aCellDef = self.model.getCellType(cellDef_or_grid)
        if aCellDef == None : return
        
        locationCells=aCellDef.getRandomEntities(aNumber, condition=condition)
        alist =[]
        for aCell in locationCells:
            alist.append(self.newAgentOnCell(aCell, attributesAndValues))
        return alist


    # ============================================================================
    # GET METHODS
    # ============================================================================
    def __MODELER_METHODS__GET_(self):
        pass

    def getRandomEntity(self, condition=None, listOfEntitiesToPickFrom=None) -> SGAgent:
        """
        Return a random agent of this type.
        
        Returns:
            SGAgent: A random agent from the list
            bool: False if no agents found
        """
        return super().getRandomEntity(condition=condition, listOfEntitiesToPickFrom=listOfEntitiesToPickFrom)

    
    # ============================================================================
    # DELETE METHODS
    # ============================================================================
    def __MODELER_METHODS__DELETE_(self):
        pass

    def deleteEntity(self, aAgent):
        """
        Delete a given agent
        args:
            aAgent (instance): the agent to be deleted
        """
        # Remove agent from its cell using the new Model-View architecture
        if hasattr(aAgent.cell, 'removeAgent'):
            aAgent.cell.removeAgent(aAgent)
        else:
            # Fallback for old architecture
            aAgent.cell.updateDepartureAgent(aAgent)
        
        # Delete the view if it exists (Model-View architecture)
        if hasattr(aAgent, 'view') and aAgent.view:
            try:
                aAgent.view.deleteLater()
            except RuntimeError:
                # View already deleted, ignore the error
                pass
        else:
            # Fallback for old architecture
            aAgent.deleteLater()
            
        self.entities.remove(aAgent)
        self.updateWatchersOnPop()
        self.updateWatchersOnAllAttributes()
        #aAgent.update()


    # ============================================================================
    # DO/DISPLAY METHODS
    # ============================================================================
    def __MODELER_METHODS__DO_DISPLAY_(self):
        pass

    def moveRandomly(self, numberOfMovement=1,condition=None):
        """
        All agents of this type move randomly.

        args:
            numberOfMovement (int): number of movements in one action
            condition (lambda function, optional): a condition that the destination cell should respect for the agent to move
        """
        
        for aAgent in self.entities[:]: # Need to iterate on a copy of the entities list, because , due to the moveByRecreating, the entities list changes during the loop
            aAgent.moveAgent(numberOfMovement=numberOfMovement,condition=condition)


# ********************************************************    

class SGTileType(SGEntityType):
    """
    SGTileType - Factory class for creating Tile entities
    
    This class acts as a factory for creating SGTile instances. It defines the properties
    and default values for a type of tile, including position, faces, colors, images,
    and stack rendering configuration.
    
    All tiles of the same type share:
    - Fixed position on cells (positionOnCell)
    - Default face (defaultFace)
    - Default colors and images for both faces
    - Stack rendering configuration
    """
    
    def __init__(self, sgModel, name, shape, defaultsize, entDefAttributesAndValues, colorForLegend=None, 
                 positionOnCell="center", defaultFace="front", frontImage=None, backImage=None, frontColor=Qt.lightGray, backColor=Qt.darkGray,
                 stackRendering=None):
        """
        Initialize a new TileType.
        
        Args:
            sgModel (SGModel): The model instance
            name (str): Name of the tile type
            shape (str): Shape of the tile ("rectTile", "circleTile", "ellipseTile", "imageTile")
            defaultsize (int): Default size of tiles of this type
            entDefAttributesAndValues (dict, optional): Default attributes and values for tiles
            colorForLegend (QColor, optional): Explicit color for legends/ControlPanels.
                If None, determined dynamically from defaultFace (uses frontColor if defaultFace="front",
                backColor if defaultFace="back")
            positionOnCell (str, optional): Fixed position on cell for all tiles of this type.
                Must be one of: "center", "topLeft", "topRight", "bottomLeft", "bottomRight", "full".
                Default: "center". Cannot be overridden when creating tiles.
            defaultFace (str, optional): Default face for new tiles ("front" or "back").
                Default: "front"
            frontImage (QPixmap, optional): Default image for the front face
            backImage (QPixmap, optional): Default image for the back face
            frontColor (QColor, optional): Default color for the front face.
                Default: Qt.lightGray
            backColor (QColor, optional): Default color for the back face.
                Default: Qt.darkGray
            stackRendering (dict, optional): Stack rendering configuration. Dictionary with keys:
                - "mode" (str): Rendering mode ("topOnly" or "offset", default: "offset")
                - "maxVisible" (int, optional): Maximum number of tiles to display (default: 5)
                - "offset" (int, optional): Pixel offset amount in offset mode (default: 3)
                - "showCounter" (bool, optional): Display counter on top tile (default: False)
                - "counterPosition" (str, optional): Counter position ("topRight", "topLeft", "bottomRight", "bottomLeft", "center", default: "topRight")
                If None, uses defaults: {"mode": "offset", "maxVisible": 5, "offset": 3, "showCounter": False, "counterPosition": "topRight"}
        """
        # Store the explicitly provided colorForLegend (if any) for potential customization
        # This will be used only if the modeler explicitly wants a different color for legends
        self._explicitDefaultColor = colorForLegend
        
        # frontColor and backColor now have default values in the signature (Qt.lightGray and Qt.darkGray)
        # No need to check for None anymore
        
        # If colorForLegend was not explicitly provided, determine it from defaultFace
        # This ensures colorForLegend matches the color of the face that is visible by default
        if colorForLegend is None:
            # Use the color of the defaultFace
            if defaultFace == "back":
                colorForLegend = backColor
            else:  # defaultFace == "front"
                colorForLegend = frontColor
        
        # Call super with the determined colorForLegend (for initialization, but property will override)
        super().__init__(sgModel, name, shape, defaultsize, entDefAttributesAndValues, colorForLegend)
        
        # Type identification attribute
        self.isTileType = True
        self.positionOnCell = positionOnCell  # Fixed position for all tiles of this type
        self.defaultFace = defaultFace  # Default face for new tiles ("front" or "back")
        self.frontImage = frontImage
        self.backImage = backImage
        self.frontColor = frontColor
        self.backColor = backColor
        
        # Stack rendering configuration
        # Set default stackRendering if not provided
        if stackRendering is None:
            stackRendering = {}
        
        # Extract and validate stack rendering parameters
        self.stackRenderMode = stackRendering.get("mode", "offset")  # "topOnly" or "offset"
        if self.stackRenderMode not in ["topOnly", "offset"]:
            raise ValueError(f"Invalid stackRendering mode: {self.stackRenderMode}. Must be one of: topOnly, offset")
        
        self.maxVisibleTiles = stackRendering.get("maxVisible", 5)  # Maximum number of tiles to display in a stack
        if not isinstance(self.maxVisibleTiles, int) or self.maxVisibleTiles < 1:
            raise ValueError(f"stackRendering maxVisible must be a positive integer, got: {self.maxVisibleTiles}")
        
        self.stackOffsetAmount = stackRendering.get("offset", 3)  # Pixel offset amount between tiles in offset mode
        if not isinstance(self.stackOffsetAmount, (int, float)) or self.stackOffsetAmount < 0:
            raise ValueError(f"stackRendering offset must be a non-negative number, got: {self.stackOffsetAmount}")
        
        self.showCounter = stackRendering.get("showCounter", False)  # Display counter on top tile
        if not isinstance(self.showCounter, bool):
            raise ValueError(f"stackRendering showCounter must be a boolean, got: {self.showCounter}")
        
        self.counterPosition = stackRendering.get("counterPosition", "topRight")  # Position of counter on tile
        valid_positions = ["topRight", "topLeft", "bottomRight", "bottomLeft", "center"]
        if self.counterPosition not in valid_positions:
            raise ValueError(f"stackRendering counterPosition must be one of {valid_positions}, got: {self.counterPosition}")
    
    @property
    def defaultShapeColor(self):
        """
        Get the default shape color dynamically based on defaultFace.
        For tiles, this returns the color of the default face (frontColor or backColor).
        This ensures that legends/ControlPanels show the color of the face that is visible by default.
        
        Returns:
            QColor: The color of the default face
        """
        # If explicit defaultColor was provided, use it (for custom legend colors)
        if self._explicitDefaultColor is not None:
            return self._explicitDefaultColor
        
        # Otherwise, return the color of the defaultFace
        if self.defaultFace == "back":
            return self.backColor
        else:  # defaultFace == "front"
            return self.frontColor
    
    @defaultShapeColor.setter
    def defaultShapeColor(self, value):
        """
        Setter for defaultShapeColor. Stores the value in a private attribute.
        This allows super().__init__() to set the value, but the property getter
        will override it with the dynamic value based on defaultFace.
        """
        # Store in private attribute (for compatibility with super().__init__)
        self._defaultShapeColor_stored = value
    
    def getDefaultShapeColor(self):
        """
        Get the default shape color dynamically based on defaultFace.
        Alias for defaultShapeColor property for consistency with other entity types.
        
        Returns:
            QColor: The color of the default face
        """
        return self.defaultShapeColor
    
    def setStackRenderMode(self, stackRendering):
        """
        Set the stack rendering configuration for this tile type.
        
        Args:
            stackRendering (dict): Stack rendering configuration. Dictionary with keys:
                - "mode" (str): Rendering mode. Must be one of:
                    - "topOnly": Only the top tile is visible
                    - "offset": Tiles are displayed with slight offsets (showing edges)
                - "maxVisible" (int, optional): Maximum number of tiles to display in a stack.
                    If not provided, uses the current maxVisibleTiles value.
                    Always shows the top tiles when limiting.
                - "offset" (int, optional): Pixel offset amount between tiles in offset rendering mode.
                    If not provided, uses the current stackOffsetAmount value.
                    Each tile is offset by this amount multiplied by its position in the visible stack.
                    Only used when mode="offset".
                - "showCounter" (bool, optional): Display a counter on the top tile showing stack size.
                    If not provided, uses the current showCounter value.
                - "counterPosition" (str, optional): Position of the counter on the tile.
                    Must be one of: "topRight", "topLeft", "bottomRight", "bottomLeft", "center".
                    If not provided, uses the current counterPosition value.
        """
        if not isinstance(stackRendering, dict):
            raise ValueError(f"stackRendering must be a dictionary, got: {type(stackRendering)}")
        
        # Update mode if provided
        if "mode" in stackRendering:
            mode = stackRendering["mode"]
            if mode not in ["topOnly", "offset"]:
                raise ValueError(f"Invalid stackRendering mode: {mode}. Must be one of: topOnly, offset")
            self.stackRenderMode = mode
        
        # Update maxVisible if provided
        if "maxVisible" in stackRendering:
            maxVisible = stackRendering["maxVisible"]
            if not isinstance(maxVisible, int) or maxVisible < 1:
                raise ValueError(f"stackRendering maxVisible must be a positive integer, got: {maxVisible}")
            self.maxVisibleTiles = maxVisible
        
        # Update offset if provided
        if "offset" in stackRendering:
            offset = stackRendering["offset"]
            if not isinstance(offset, (int, float)) or offset < 0:
                raise ValueError(f"stackRendering offset must be a non-negative number, got: {offset}")
            self.stackOffsetAmount = offset
        
        # Update showCounter if provided
        if "showCounter" in stackRendering:
            showCounter = stackRendering["showCounter"]
            if not isinstance(showCounter, bool):
                raise ValueError(f"stackRendering showCounter must be a boolean, got: {showCounter}")
            self.showCounter = showCounter
        
        # Update counterPosition if provided
        if "counterPosition" in stackRendering:
            counterPosition = stackRendering["counterPosition"]
            valid_positions = ["topRight", "topLeft", "bottomRight", "bottomLeft", "center"]
            if counterPosition not in valid_positions:
                raise ValueError(f"stackRendering counterPosition must be one of {valid_positions}, got: {counterPosition}")
            self.counterPosition = counterPosition
        
        # Update all existing tile views to reflect the change
        for tile in self.entities:
            if hasattr(tile, 'view') and tile.view:
                tile.view.update()

    # ===================NEW/ADD/SET METHODS DEVELOPER METHODS==============================================  
    def newTileOnCellWithModelView(self, aCell, face=None, attributesAndValues=None, 
                                    frontImage=None, backImage=None, popupImage=None):
        """
        Create a new tile using Model-View architecture (internal method).
        Centralizes image handling for all tile creation methods.
        
        Args:
            aCell: The cell where the tile will be placed
            face: Initial face ("front" or "back", optional, uses defaultFace if None)
            attributesAndValues: Initial attributes and values
            frontImage: Image for the front face (optional, uses tileType default if None)
            backImage: Image for the back face (optional, uses tileType default if None)
            popupImage: Not used for tiles, kept for compatibility
            
        Returns:
            tuple: (tile_model, tile_view) - The tile model and view pair
        """
        if aCell == None: 
            return None
            
        from mainClasses.SGEntityFactory import SGEntityFactory
        
        # Use default face if not specified
        if face is None:
            face = self.defaultFace
        
        # Use provided images or defaults from tileType
        front_img = frontImage if frontImage is not None else self.frontImage
        back_img = backImage if backImage is not None else self.backImage
        
        # Create tile using factory (position is fixed by TileType, handled in factory)
        tile_model, tile_view = SGEntityFactory.newTileWithModelView(
            self, aCell, attributesAndValues, face, 
            front_img, 
            back_img, 
            self.frontColor, 
            self.backColor
        )
        
        # Add to entities list (store the model)
        self.entities.append(tile_model)
        
        # Update watchers
        self.updateWatchersOnPop()
        self.updateWatchersOnAllAttributes()
        
        # Get grid reference for magnifier mode check
        grid = None
        if hasattr(aCell, 'grid'):
            grid = aCell.grid
        
        # Update zoom if in magnifier mode (must be done before getPositionInCell)
        if grid and hasattr(grid, 'zoomMode') and grid.zoomMode == "magnifier" and hasattr(grid, 'zoom'):
            tile_model.updateZoom(grid.zoom)
        
        # Position and show the tile
        tile_view.getPositionInCell()
        tile_view.show()
        
        # Apply clipping if in magnifier mode
        if grid and hasattr(grid, 'zoomMode') and grid.zoomMode == "magnifier":
            tile_x = tile_view.xCoord
            tile_y = tile_view.yCoord
            tile_size = tile_model.size  # Read from model (view.size property reads from model)
            grid._clipEntityToVisibleArea(tile_view, tile_x, tile_y, tile_size)
        
        return tile_model, tile_view
    
    # ============================================================================
    # MODELER METHODS
    # ============================================================================
    def __MODELER_METHODS__(self):
        pass
    # ============================================================================
    # NEW/ADD/SET METHODS
    # ============================================================================
    def __MODELER_METHODS__NEW__(self):
        pass

    def newTileOnCell(self, aCell, face=None, attributesAndValues=None, frontImage=None, backImage=None) -> SGTile:
        """
        Create a new tile on a specific cell.
        If a tile of the same type already exists on this cell, automatically stacks on top of it.
        The position is fixed by the TileType (positionOnCell) and cannot be overridden.
        
        Args:
            aCell (SGCell): Cell where the tile will be placed
            face (str, optional): Initial face ("front" or "back", uses defaultFace if None)
            attributesAndValues (dict, optional): Initial attributes and values for the tile
            frontImage (QPixmap, optional): Image for the front face (overrides tileType default)
            backImage (QPixmap, optional): Image for the back face (overrides tileType default)
            
        Returns:
            SGTile: The created tile model, or None if creation failed
        """
        if aCell == None:
            return None

        # Use fixed position from TileType (cannot be overridden)
        position = self.positionOnCell

        # Check if there's already a tile of this type on this cell
        if hasattr(aCell, 'getStack'):
            stack = aCell.getStack(self)
            existing_top_tile = stack.topTile()
            # Check if the existing tile is of the same type
            if existing_top_tile is not None and existing_top_tile.type == self:
                # Redirect to newTileOnTile to stack on top (pass images directly)
                return self.newTileOnTile(existing_top_tile, face, attributesAndValues, frontImage, backImage)

        # No existing tile of same type on this cell, create normally
        # Use Model-View method with image support (centralized image handling)
        result = self.newTileOnCellWithModelView(aCell, face, attributesAndValues, frontImage, backImage)

        if result is None:
            return None

        # Extract only the model from the tuple
        tile_model, tile_view = result

        # Return only the tile for modelers
        return tile_model

    def newStackOnCell(self, aCell, count, face=None, attributesAndValues=None, images=None, frontImage=None, backImage=None, frontImages=None, backImages=None) -> SGStack:
        """
        Create a stack of multiple tiles on a specific cell.
        This is a helper method that simplifies creating multiple tiles and getting the resulting stack.
        
        Args:
            aCell (SGCell): Cell where the tiles will be placed
            count (int): Number of tiles to create in the stack
            face (str, optional): Initial face ("front" or "back", uses defaultFace if None)
            attributesAndValues (dict, optional): Initial attributes and values for all tiles
            frontImages (list, optional): List of images (QPixmap objects) for the front face.
                If provided, a random image from this list will be selected for each tile's front face.
            backImages (list, optional): List of images (QPixmap objects) for the back face.
                If provided, a random image from this list will be selected for each tile's back face.
            images (list, optional): Deprecated. List of images (QPixmap objects). 
                If provided, a random image from this list will be selected for each tile.
                The image will be assigned to the face specified by the 'face' parameter (or defaultFace).
                Use 'frontImages' or 'backImages' instead for clarity.
            frontImage (QPixmap, optional): Specific image for the front face of all tiles.
                If provided, all tiles will use this same image for the front face.
            backImage (QPixmap, optional): Specific image for the back face of all tiles.
                If provided, all tiles will use this same image for the back face.
                
        Returns:
            SGStack: The stack containing all created tiles
            
        Note:
            Priority order for images:
            1. If 'frontImages' or 'backImages' lists are provided, randomly selects from them for each tile
            2. If 'images' list is provided (deprecated), randomly selects from it based on 'face' parameter
            3. Otherwise, uses 'frontImage' or 'backImage' if provided
            4. Otherwise, uses tileType default images
            
        Example:
            # Create a stack of 30 tiles with random images on the back face
            images = model.loadImagesFromDirectory("path/to/images")
            stack = Tile.newStackOnCell(cell, 30, backImages=images)
            
            # Create a stack with random images on both faces
            stack = Tile.newStackOnCell(cell, 10, frontImages=front_images, backImages=back_images)
            
            # Create a stack with the same image for all tiles
            stack = Tile.newStackOnCell(cell, 10, backImage=my_image)
            
            # Create a stack without images (uses defaults)
            stack = Tile.newStackOnCell(cell, 5)
        """
        if aCell is None:
            return None
        
        import random
        
        # Create all tiles
        for i in range(count):
            # Determine which image to use for this tile
            front_img = frontImage
            back_img = backImage
            
            # If frontImages list is provided, randomly select from it
            if frontImages is not None and len(frontImages) > 0:
                front_img = random.choice(frontImages)
            
            # If backImages list is provided, randomly select from it
            if backImages is not None and len(backImages) > 0:
                back_img = random.choice(backImages)
            
            # Legacy support: if images list is provided (deprecated), use it with face parameter
            if images is not None and len(images) > 0 and frontImages is None and backImages is None:
                selected_image = random.choice(images)
                # Determine which face to use based on provided face or defaultFace
                current_face = face if face is not None else self.defaultFace
                if current_face == "back":
                    back_img = selected_image
                else:
                    front_img = selected_image
            
            # Create the tile
            self.newTileOnCell(aCell, face=face, attributesAndValues=attributesAndValues, 
                             frontImage=front_img, backImage=back_img)
        
        # Return the stack
        return aCell.getStack(self)

    def newStackOnCellWithPairedData(self, aCell, frontImages=None, backImages=None, attributesList=None, face=None) -> SGStack:
        """
        Create a stack of tiles where each tile gets a specific image and attributes in guaranteed correspondence.
        
        This method ensures that frontImages[i] is paired with attributesList[i] for each tile.
        Unlike newStackOnCell which randomly selects images, this method maintains strict order.
        
        Args:
            aCell (SGCell): Cell where the tiles will be placed
            frontImages (list, optional): List of QPixmap objects for front faces (one per tile, in order).
                If provided, must have same length as attributesList.
            backImages (list, optional): List of QPixmap objects for back faces (one per tile, in order).
                If provided, must have same length as attributesList. If None, uses tileType default backImage.
            attributesList (list, optional): List of dicts containing attributes for each tile (one per tile, in order).
                Each dict will be passed as attributesAndValues to the corresponding tile.
                If None, no attributes are set.
            face (str, optional): Initial face for all tiles ("front" or "back", uses defaultFace if None)
                
        Returns:
            SGStack: The stack containing all created tiles
            
        Note:
            - frontImages and attributesList must have the same length if both are provided
            - If only frontImages is provided, creates tiles with those images but no attributes
            - If only attributesList is provided, creates tiles with those attributes but uses default images
            - If neither is provided, creates a single tile with defaults
            
        Example:
            # Create stack with paired images and attributes
            images = [img1, img2, img3]
            attrs = [{"name": "tile1"}, {"name": "tile2"}, {"name": "tile3"}]
            stack = Tile.newStackOnCellWithPairedData(cell, frontImages=images, attributesList=attrs)
            
            # Create stack with only images (no attributes)
            stack = Tile.newStackOnCellWithPairedData(cell, frontImages=images)
            
            # Create stack with only attributes (uses default images)
            stack = Tile.newStackOnCellWithPairedData(cell, attributesList=attrs)
        """
        if aCell is None:
            return None
        
        # Determine count from the longest provided list
        count = 0
        if frontImages is not None:
            count = max(count, len(frontImages))
        if backImages is not None:
            count = max(count, len(backImages))
        if attributesList is not None:
            count = max(count, len(attributesList))
        
        # If no lists provided, create a single tile
        if count == 0:
            count = 1
        
        # Validate that all provided lists have the same length
        if frontImages is not None and len(frontImages) != count:
            raise ValueError(f"frontImages length ({len(frontImages)}) must match count ({count})")
        if backImages is not None and len(backImages) != count:
            raise ValueError(f"backImages length ({len(backImages)}) must match count ({count})")
        if attributesList is not None and len(attributesList) != count:
            raise ValueError(f"attributesList length ({len(attributesList)}) must match count ({count})")
        
        # Create tiles one by one with guaranteed correspondence
        for i in range(count):
            # Get image for this tile (if provided)
            front_img = frontImages[i] if frontImages is not None else None
            back_img = backImages[i] if backImages is not None else None
            
            # Get attributes for this tile (if provided)
            attrs = attributesList[i] if attributesList is not None else None
            
            # Create the tile with specific image and attributes
            self.newTileOnCell(aCell, face=face, attributesAndValues=attrs, 
                             frontImage=front_img, backImage=back_img)
        
        # Return the stack
        return aCell.getStack(self)

    def newStackOnCellFromCSV(self, aCell, csv_file, columns_mapping, image_dir=None, face=None, shuffle=True) -> SGStack:
        """
        Create a stack of tiles from a CSV file with flexible column mapping.
        
        This method reads tile data from a CSV file and creates tiles with images, attributes,
        and quantities based on the columns_mapping configuration.
        
        Args:
            aCell (SGCell): Cell where the tiles will be placed
            csv_file (dict): Dictionary with CSV file configuration. Must contain:
                - 'path' (str or Path): Path to the CSV file
                - 'delimiter' (str, optional): CSV delimiter (default: ';')
            columns_mapping (dict): Mapping from CSV column names to tile properties.
                Format:
                - Attributes: ('attribute', 'attr_name') - tuple for string attribute
                - Attributes with types: ('attribute', 'attr_name', 'list') for comma-separated lists, 
                  ('attribute', 'attr_name', 'int') or ('attribute', 'attr_name', 'number') for integers,
                  ('attribute', 'attr_name', 'float') for floats
                - Images/Colors/Quantity: 'frontImage', 'backImage', 'frontColor', 'backColor', 'quantity' - string
                - Columns not in mapping are ignored
            image_dir (str or Path, optional): Directory containing image files. Required if mapping includes image columns.
            face (str, optional): Initial face for all tiles ("front" or "back", uses defaultFace if None)
            shuffle (bool, optional): Whether to shuffle tiles after creation (default: True)
                
        Returns:
            SGStack: The stack containing all created tiles
            
        Example:
            # With explicit image column in CSV
            columns_mapping = {
                'name': ('attribute', 'tile_name'),
                'category': ('attribute', 'category'),
                'image': 'frontImage',
                'nb': 'quantity'
            }
            stack = Tile.newStackOnCellFromCSV(cell, {'path': 'tiles.csv', 'delimiter': ';'}, columns_mapping, image_dir='images/')
            
            # With image column in CSV
            columns_mapping = {
                'name': ('attribute', 'tile_name'),
                'category': ('attribute', 'category'),
                'image': 'frontImage',
                'nb': 'quantity'
            }
            stack = Tile.newStackOnCellFromCSV(cell, {'path': 'tiles.csv', 'delimiter': ';'}, columns_mapping, image_dir='images/')
        """
        import csv
        from pathlib import Path
        
        if aCell is None:
            return None
        
        # Extract csv_path and delimiter from csv_file dict
        csv_path = csv_file.get('path')
        delimiter = csv_file.get('delimiter', ';')
        
        if csv_path is None:
            raise ValueError("csv_file must contain 'path' key")
        
        csv_path = Path(csv_path)
        if not csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_path}")
        
        if image_dir is not None:
            image_dir = Path(image_dir)
            if not image_dir.exists():
                raise FileNotFoundError(f"Image directory not found: {image_dir}")
        
        # Lists to collect tile data
        front_images = []
        back_images = []
        front_colors = []
        back_colors = []
        attributes_list = []
        
        # Read CSV file
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            for row in reader:
                # Strip whitespace from keys and values
                row = {k.strip(): v.strip() if v else '' for k, v in row.items()}
                
                # Process quantity (if specified in mapping)
                quantity = 1
                quantity_col = None
                for col_name, mapping_value in columns_mapping.items():
                    if mapping_value == 'quantity':
                        quantity_col = col_name
                        break
                
                if quantity_col and quantity_col in row:
                    try:
                        quantity = int(row[quantity_col])
                    except ValueError:
                        quantity = 1
                
                # Process each row quantity times
                for q in range(quantity):
                    # Process images
                    front_img = None
                    back_img = None
                    front_color = None
                    back_color = None
                    
                    for col_name, mapping_value in columns_mapping.items():
                        if col_name not in row:
                            continue
                        
                        col_value = row[col_name].strip()
                        if not col_value:
                            continue
                        
                        # Handle image mappings
                        if mapping_value == 'frontImage':
                            if image_dir is None:
                                raise ValueError("image_dir must be provided when using 'frontImage' mapping")
                            img_path = image_dir / col_value
                            if img_path.exists():
                                pixmap = QPixmap(str(img_path))
                                if not pixmap.isNull():
                                    front_img = pixmap
                        elif mapping_value == 'backImage':
                            if image_dir is None:
                                raise ValueError("image_dir must be provided when using 'backImage' mapping")
                            img_path = image_dir / col_value
                            if img_path.exists():
                                pixmap = QPixmap(str(img_path))
                                if not pixmap.isNull():
                                    back_img = pixmap
                    
                    # Handle color mappings
                    for col_name, mapping_value in columns_mapping.items():
                        if col_name not in row:
                            continue
                        col_value = row[col_name].strip()
                        if mapping_value == 'frontColor':
                            try:
                                front_color = QColor(col_value)
                            except:
                                pass
                        elif mapping_value == 'backColor':
                            try:
                                back_color = QColor(col_value)
                            except:
                                pass
                    
                    # Process attributes
                    tile_attrs = {}
                    for col_name, mapping_value in columns_mapping.items():
                        if col_name not in row:
                            continue
                        
                        col_value = row[col_name].strip()
                        
                        # Skip quantity column (already processed)
                        if mapping_value == 'quantity':
                            continue
                        
                        # Skip image/color columns (already processed)
                        if mapping_value in ['frontImage', 'backImage', 'frontColor', 'backColor']:
                            continue
                        
                        # Handle attribute mappings
                        if isinstance(mapping_value, tuple) and len(mapping_value) >= 2 and mapping_value[0] == 'attribute':
                            attr_name = mapping_value[1]
                            # Check attribute type (third element: 'list', 'int', 'float', 'number')
                            attr_type = mapping_value[2] if len(mapping_value) >= 3 else None
                            is_list = (attr_type == 'list')
                            
                            if is_list:
                                if col_value:
                                    tile_attrs[attr_name] = [item.strip() for item in col_value.split(',') if item.strip()]
                                else:
                                    tile_attrs[attr_name] = []
                            elif attr_type in ('int', 'number'):
                                # Parse as integer
                                try:
                                    tile_attrs[attr_name] = int(col_value) if col_value else 0
                                except ValueError:
                                    tile_attrs[attr_name] = 0
                            elif attr_type == 'float':
                                # Parse as float
                                try:
                                    tile_attrs[attr_name] = float(col_value) if col_value else 0.0
                                except ValueError:
                                    tile_attrs[attr_name] = 0.0
                            else:
                                # Default: store as string
                                tile_attrs[attr_name] = col_value
                    
                    # Append to lists
                    front_images.append(front_img)
                    back_images.append(back_img if back_img else None)
                    front_colors.append(front_color)
                    back_colors.append(back_color)
                    attributes_list.append(tile_attrs)
        
        # Shuffle if requested (keeping images and attributes synchronized)
        if shuffle and len(front_images) > 0:
            combined = list(zip(front_images, back_images, front_colors, back_colors, attributes_list))
            random.shuffle(combined)
            front_images, back_images, front_colors, back_colors, attributes_list = zip(*combined)
            front_images = list(front_images)
            back_images = list(back_images)
            front_colors = list(front_colors)
            back_colors = list(back_colors)
            attributes_list = list(attributes_list)
        
        # Note: Colors are not directly supported by newStackOnCellWithPairedData
        # They would need to be set after tile creation if needed
        # For now, we'll focus on images and attributes
        
        # Use newStackOnCellWithPairedData to create the stack
        return self.newStackOnCellWithPairedData(
            aCell,
            frontImages=front_images if any(front_images) else None,
            backImages=back_images if any(back_images) else None,
            attributesList=attributes_list if attributes_list else None,
            face=face
        )

    def newTileAtCoords(self, cellDef_or_grid=None, x=None, y=None, face=None, attributesAndValues=None, frontImage=None, backImage=None) -> SGTile:
        """
        Create a new tile at specific grid coordinates.
        
        The position on the cell is fixed by the TileType (positionOnCell) and cannot be overridden.
        If a tile of the same type already exists at those coordinates, automatically stacks on top of it.
        
        Args:
            cellDef_or_grid (SGCellType or SGGrid, optional): The cell type or grid to use.
                If None, uses the first available cell type and grid.
            x (int, optional): Column position in grid (1-indexed). If None, random.
            y (int, optional): Row position in grid (1-indexed). If None, random.
            face (str, optional): Initial face ("front" or "back", uses defaultFace if None)
            attributesAndValues (dict, optional): Initial attributes and values for the tile
            frontImage (QPixmap, optional): Image for the front face (overrides tileType default)
            backImage (QPixmap, optional): Image for the back face (overrides tileType default)
            
        Flexible calling patterns:
            - newTileAtCoords(x, y, ...)
            - newTileAtCoords((x, y), ...)
            - newTileAtCoords(cellDef_or_grid, x, y, ...)
            
        Returns:
            SGTile: The created tile model, or None if creation failed
        """
        # Normalize arguments to support calls like newTileAtCoords(3,3) or newTileAtCoords((3,3))
        if isinstance(cellDef_or_grid, (tuple, list)) and len(cellDef_or_grid) == 2 and x is None and y is None:
            x, y = int(cellDef_or_grid[0]), int(cellDef_or_grid[1])
            cellDef_or_grid = None
        elif isinstance(cellDef_or_grid, int) and isinstance(x, int) and y is None:
            # Called as newTileAtCoords(x, y, ...)
            x, y = cellDef_or_grid, x
            cellDef_or_grid = None
        elif isinstance(x, (tuple, list)) and len(x) == 2 and y is None:
            # Called as newTileAtCoords(cellDef_or_grid, (x, y), ...)
            x, y = int(x[0]), int(x[1])

        # Normalize argument cellDef_or_grid
        if not cellDef_or_grid:
            from mainClasses.SGExtensions import first_value
            aCellDef = first_value(self.model.cellTypes, None)
        else: 
            aCellDef = self.model.getCellType(cellDef_or_grid)
        if aCellDef == None: 
            return None
        aGrid = self.model.getGrid(aCellDef)

        if x == None: 
            import random
            x = random.randint(1, aGrid.columns)
        if y == None: 
            y = random.randint(1, aGrid.rows)
        locationCell = aCellDef.getCell(x, y)
        return self.newTileOnCell(locationCell, face, attributesAndValues, frontImage, backImage)
    
    def newTileOnTile(self, aTile, face=None, attributesAndValues=None, frontImage=None, backImage=None) -> SGTile:
        """
        Create a new tile stacked on top of an existing tile.
        
        The new tile will be placed on the same cell and position as the existing tile,
        with a layer automatically set to be on top of the stack.
        
        Args:
            aTile (SGTile): The tile to stack on top of. Must be of the same type.
            face (str, optional): Initial face ("front" or "back", uses defaultFace if None)
            attributesAndValues (dict, optional): Initial attributes and values for the new tile
            frontImage (QPixmap, optional): Image for the front face (overrides tileType default)
            backImage (QPixmap, optional): Image for the back face (overrides tileType default)
            
        Returns:
            SGTile: The created tile model, or None if creation failed
            
        Raises:
            ValueError: If aTile is not of the same type as this TileType
        """
        if aTile == None:
            return None
        
        # Check that we're stacking tiles of the same type
        if aTile.type != self:
            raise ValueError('Can only stack tiles of the same type')
        
        # Get the cell and position from the existing tile
        cell = aTile.cell
        position = aTile.position
        
        # Get the highest layer in the stack at this position
        max_layer = aTile.layer
        if cell and hasattr(cell, 'getTilesAtPosition'):
            tiles_at_pos = cell.getTilesAtPosition(position, self)
            if tiles_at_pos:
                max_layer = max(tile.layer for tile in tiles_at_pos)
        
        # Create new tile directly using newTileOnCellWithModelView (Option 1: avoids recursion)
        # This bypasses the auto-stacking check in newTileOnCell()
        result = self.newTileOnCellWithModelView(cell, face, attributesAndValues, frontImage, backImage)
        
        if result is None:
            return None
        
        # Extract the model from the tuple
        new_tile, tile_view = result
        
        # Set layer one higher than the max layer in the stack
        new_tile.setLayer(max_layer + 1)
        
        return new_tile
    
    def newTilesWithImages(self, cells, images_directory, num_images=None, repetitions=2, shuffle=True, face="back"):
        """
        Create tiles with images repeated a specified number of times (pairs, triplets, etc.).
        Automatically loads valid images from a directory, creates groups, shuffles them, and places tiles on cells.
        The position on cells is fixed by the TileType (positionOnCell) and cannot be overridden.
        
        Args:
            cells (list): List of cells where tiles will be placed
            images_directory (str or Path): Path to directory containing image files
            num_images (int, optional): Number of unique images to use. If None, uses all available valid images.
            repetitions (int, optional): Number of times each image should appear (default: 2 for pairs)
                - 1 = simplets (each image appears once)
                - 2 = pairs (each image appears twice, useful for Memory games)
                - 3 = triplets (each image appears three times)
                - etc.
            shuffle (bool, optional): Whether to shuffle the images before placing (default: True)
            face (str, optional): Initial face for tiles ("front" or "back", default: "back")
            
        Returns:
            list: List of created tiles
            
        Example:
            # Create Memory game tiles with image pairs (8 pairs = 16 tiles)
            cells = [Cell.getCell(x, y) for x in range(1, 5) for y in range(1, 5)]
            tiles = CardTile.newTilesWithImages(
                cells=cells,
                images_directory="./images/memory",
                num_images=8,
                repetitions=2,  # Pairs
                shuffle=True,
                face="back"
            )
            
            # Create tiles with triplets (5 images × 3 = 15 tiles)
            tiles = CardTile.newTilesWithImages(
                cells=cells[:15],
                images_directory="./images/memory",
                num_images=5,
                repetitions=3,  # Triplets
                shuffle=True
            )
            
            # Use all available images as simplets (each image once)
            tiles = CardTile.newTilesWithImages(
                cells=cells,
                images_directory="./images/memory",
                repetitions=1,  # Singlets
                shuffle=True
            )
        """
        from pathlib import Path
        from PyQt6.QtGui import QPixmap
        import random
        
        # Convert to Path if string
        images_dir = Path(images_directory) if isinstance(images_directory, str) else images_directory
        
        if not images_dir.exists():
            raise ValueError(f"Images directory not found: {images_dir}")
        
        # Load and validate image files (filter out invalid images)
        image_extensions = [".jpg", ".jpeg", ".png", ".bmp", ".gif", ".svg"]
        all_files = []
        for ext in image_extensions:
            all_files.extend(list(images_dir.glob(f"*{ext}")))
            all_files.extend(list(images_dir.glob(f"*{ext.upper()}")))
        
        # Remove duplicates (in case filesystem is case-insensitive like Windows)
        # Use normalized paths to avoid duplicates
        seen_files = set()
        unique_files = []
        for img_file in all_files:
            normalized_path = str(img_file).lower()
            if normalized_path not in seen_files:
                seen_files.add(normalized_path)
                unique_files.append(img_file)
        
        # Validate images by trying to load them
        valid_images = []
        for img_file in sorted(unique_files):
            pixmap = QPixmap(str(img_file))
            if not pixmap.isNull() and pixmap.width() > 0 and pixmap.height() > 0:
                valid_images.append(pixmap)
        
        if len(valid_images) == 0:
            raise ValueError(f"No valid image files found in directory: {images_dir}")
        
        # Determine number of unique images to use
        if num_images is None:
            num_images = len(valid_images)
        
        if len(valid_images) < num_images:
            raise ValueError(f"Not enough valid images found. Expected {num_images}, found {len(valid_images)}")
        
        # Calculate total number of tiles needed
        total_tiles_needed = num_images * repetitions
        
        if len(cells) < total_tiles_needed:
            raise ValueError(f"Not enough cells provided. Expected at least {total_tiles_needed}, got {len(cells)}")
        
        # Create image groups: each image appears 'repetitions' times
        image_list = []
        for pixmap in valid_images[:num_images]:
            for _ in range(repetitions):
                image_list.append(pixmap)
        
        # Shuffle if requested
        if shuffle:
            random.shuffle(image_list)
        
        # Create tiles on cells with assigned images
        created_tiles = []
        for i, cell in enumerate(cells[:len(image_list)]):
            front_image = image_list[i]
            tile = self.newTileOnCell(cell, face=face, frontImage=front_image)
            if tile:
                created_tiles.append(tile)
        
        return created_tiles

    # ============================================================================
    # GET METHODS
    # ============================================================================
    def __MODELER_METHODS__GET__(self):
        pass

    def getAllTiles(self):
        """Get all tiles of this type"""
        return self.entities
    
    def getTileById(self, id):
        """Get a tile by its ID"""
        for tile in self.entities:
            if tile.id == id:
                return tile
        return None
    
    def getTilesOnCell(self, cell):
        """Get all tiles of this type on a specific cell"""
        tiles = []
        for tile in self.entities:
            if tile.cell == cell:
                tiles.append(tile)
        return tiles
    
    def getAllStacks(self):
        """
        Get all stacks (groups of tiles at the same position on the same cell).
        
        Returns:
            dict: Dictionary mapping (cell, position) tuples to lists of tiles
        """
        stacks = {}
        for tile in self.entities:
            if tile.cell:
                key = (tile.cell, tile.position)
                if key not in stacks:
                    stacks[key] = []
                stacks[key].append(tile)
        return stacks

    # ============================================================================
    # DELETE METHODS
    # ============================================================================
    def __MODELER_METHODS__DELETE__(self):
        pass

    def deleteTile(self, aTile):
        """
        Delete a given tile
        args:
            aTile (instance): the tile to be deleted
        """
        # Remove tile from its cell
        if hasattr(aTile.cell, 'removeTile'):
            aTile.cell.removeTile(aTile)
        
        # Delete the view if it exists
        if hasattr(aTile, 'view') and aTile.view:
            try:
                aTile.view.deleteLater()
            except RuntimeError:
                # View already deleted, ignore the error
                pass
            
        self.entities.remove(aTile)
        self.updateWatchersOnPop()
        self.updateWatchersOnAllAttributes()
    
    def deleteEntity(self, aTile):
        """
        Delete a given tile (alias for deleteTile to match SGEntityType interface)
        args:
            aTile (instance): the tile to be deleted
        """
        self.deleteTile(aTile)
