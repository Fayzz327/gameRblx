--!strict

local Shared = script.Parent.Parent
local CarCatalog = require(Shared:WaitForChild("Catalogs"):WaitForChild("CarCatalog"))
local Config = require(Shared:WaitForChild("Config"))
local Types = require(Shared:WaitForChild("Types"))
local Primitives = require(script.Parent:WaitForChild("BlockoutPrimitives"))
local PartBlockoutBuilder = require(script.Parent:WaitForChild("PartBlockoutBuilder"))

export type AssembleOptions = {
	Anchored: boolean?,
	UseElementAccentOnParts: boolean?,
	OwnerUserId: number?,
}

local CarBlockoutBuilder = {}

-- Default thematic loadouts used when showcasing each elemental car cleanly
local SHOWROOM_LOADOUTS: { [string]: Types.CarModLoadout } = {
	IceCar = { CarId = "IceCar", Armor = "AeroSplitter", Engine = "DriftTurbo", Tires = "DriftSlicks", Core = "CryoCapacitor" },
	FireCar = { CarId = "FireCar", Armor = "SpikedJuggernaut", Engine = "V8Supercharger", Tires = "StreetGrip", Core = "ThermalCoil" },
	WindCar = { CarId = "WindCar", Armor = "AeroSplitter", Engine = "DriftTurbo", Tires = "HydroAeroBlades", Core = "StandardCell" },
	EarthCar = { CarId = "EarthCar", Armor = "BullbarRam", Engine = "V8Supercharger", Tires = "TerraClawTreads", Core = "StandardCell" },
	LightningCar = { CarId = "LightningCar", Armor = "AeroSplitter", Engine = "TwinCryoTurbine", Tires = "DriftSlicks", Core = "VoltOverdriveCore" },
	WaterCar = { CarId = "WaterCar", Armor = "SteelBumper", Engine = "TwinCryoTurbine", Tires = "HydroAeroBlades", Core = "CryoCapacitor" },
	MetalCar = { CarId = "MetalCar", Armor = "BullbarRam", Engine = "V8Supercharger", Tires = "TerraClawTreads", Core = "VoltOverdriveCore" },
	ToxicCar = { CarId = "ToxicCar", Armor = "SpikedJuggernaut", Engine = "InlineTwin", Tires = "HydroAeroBlades", Core = "ThermalCoil" },
	NatureCar = { CarId = "NatureCar", Armor = "SteelBumper", Engine = "InlineTwin", Tires = "TerraClawTreads", Core = "CryoCapacitor" },
	ShadowCar = { CarId = "ShadowCar", Armor = "AeroSplitter", Engine = "TwinCryoTurbine", Tires = "MagLevHoverPods", Core = "VoltOverdriveCore" },
	LightCar = { CarId = "LightCar", Armor = "AegisPrismGuard", Engine = "SingularityThruster", Tires = "MagLevHoverPods", Core = "ChronoRiftReactor" },
	GravityCar = { CarId = "GravityCar", Armor = "AegisPrismGuard", Engine = "SingularityThruster", Tires = "MagLevHoverPods", Core = "ChronoRiftReactor" },
	ChronoCar = { CarId = "ChronoCar", Armor = "AegisPrismGuard", Engine = "SingularityThruster", Tires = "DriftSlicks", Core = "ChronoRiftReactor" },
	VoidCar = { CarId = "VoidCar", Armor = "AegisPrismGuard", Engine = "SingularityThruster", Tires = "MagLevHoverPods", Core = "ChronoRiftReactor" },
}

local function addBodyPart(
	parent: Instance,
	size: Vector3,
	localCF: CFrame,
	color: Color3,
	material: Enum.Material?,
	shape: Enum.PartType?,
	name: string?
): Part
	return Primitives.CreatePart({
		Name = name or "BodyPart",
		Size = size,
		CFrame = localCF,
		Color = color,
		Material = material or Enum.Material.SmoothPlastic,
		Shape = shape,
		Parent = parent,
	})
end

local function addBodyWedge(
	parent: Instance,
	size: Vector3,
	localCF: CFrame,
	color: Color3,
	material: Enum.Material?,
	name: string?
): WedgePart
	return Primitives.CreateWedge({
		Name = name or "BodyWedge",
		Size = size,
		CFrame = localCF,
		Color = color,
		Material = material or Enum.Material.SmoothPlastic,
		Parent = parent,
	})
end

local function buildSignatureStyle(bodyFolder: Folder, def: Types.CarBlueprint)
	local w = def.ChassisSize.X
	local h = def.ChassisSize.Y
	local l = def.ChassisSize.Z
	local halfW = w * 0.5
	local halfH = h * 0.5
	local halfL = l * 0.5
	local primary = def.PrimaryColor
	local secondary = def.SecondaryColor
	local accent = def.AccentColor
	local style = def.BodyStyle

	if style == "AeroWedge" then
		-- Ice: swept twin cryo rear fins + frosty nose chevron
		for _, side in ipairs({ -1, 1 }) do
			addBodyWedge(bodyFolder, Vector3.new(0.22, 0.9, 1.8), CFrame.new(side * (halfW - 0.15), halfH + 0.35, halfL - 1.15), primary, Enum.Material.Ice, "CryoFin")
			addBodyPart(bodyFolder, Vector3.new(0.1, 0.14, 2.2), CFrame.new(side * (halfW - 0.15), halfH + 0.08, -0.5), accent, Enum.Material.Neon, nil, "IceStrip")
		end
	elseif style == "MuscleCoupe" then
		-- Fire: wide flared rear haunches + glowing side flame vents
		for _, side in ipairs({ -1, 1 }) do
			addBodyPart(bodyFolder, Vector3.new(0.45, 0.65, 2.4), CFrame.new(side * (halfW + 0.05), 0.1, halfL * 0.35), primary, Enum.Material.SmoothPlastic, nil, "RearHaunch")
			for i = 0, 2 do
				addBodyPart(bodyFolder, Vector3.new(0.12, 0.14, 0.45), CFrame.new(side * (halfW + 0.25), 0.05 + i * 0.16, -0.6 + i * 0.55), accent, Enum.Material.Neon, nil, "FlameVent")
			end
		end
	elseif style == "GliderWing" then
		-- Wind: deployable side winglet pods + wide sleek rear glider wing
		for _, side in ipairs({ -1, 1 }) do
			addBodyWedge(
				bodyFolder,
				Vector3.new(0.18, 1.35, 2.1),
				CFrame.new(side * (halfW + 0.55), 0.18, 0.4) * CFrame.Angles(0, 0, side * math.rad(-75)),
				primary,
				Enum.Material.SmoothPlastic,
				"AeroWinglet"
			)
			addBodyPart(bodyFolder, Vector3.new(1.2, 0.08, 0.16), CFrame.new(side * (halfW + 0.55), 0.24, 1.35), accent, Enum.Material.Neon, nil, "WingEdge")
		end
		addBodyPart(bodyFolder, Vector3.new(w + 1.1, 0.14, 0.72), CFrame.new(0, halfH + 0.95, halfL - 0.35), secondary, Enum.Material.SmoothPlastic, nil, "GliderSpoiler")
	elseif style == "HeavyBrawler" then
		-- Earth: bulky armored wheel arches + roof armor slab
		addBodyPart(bodyFolder, Vector3.new(w * 0.72, 0.24, 2.1), CFrame.new(0, halfH + 0.85, -0.45), secondary, Enum.Material.DiamondPlate, nil, "RoofPlate")
		for _, side in ipairs({ -1, 1 }) do
			addBodyPart(bodyFolder, Vector3.new(0.55, 0.52, l * 0.88), CFrame.new(side * (halfW + 0.08), 0.18, 0), secondary, Enum.Material.Concrete, nil, "RockFender")
			addBodyPart(bodyFolder, Vector3.new(0.12, 0.16, l * 0.65), CFrame.new(side * (halfW + 0.36), 0.18, 0), accent, Enum.Material.Neon, nil, "EarthTrim")
		end
	elseif style == "StealthBolt" then
		-- Lightning: angular side lightning blades + rear twin voltage antennas
		for _, side in ipairs({ -1, 1 }) do
			addBodyWedge(
				bodyFolder,
				Vector3.new(0.2, 0.55, 2.6),
				CFrame.new(side * (halfW + 0.18), 0.15, 0.2) * CFrame.Angles(0, side * math.rad(-10), 0),
				accent,
				Enum.Material.Neon,
				"VoltBlade"
			)
			addBodyPart(
				bodyFolder,
				Vector3.new(0.12, 1.1, 0.12),
				CFrame.new(side * (halfW * 0.72), halfH + 0.65, halfL - 0.4) * CFrame.Angles(math.rad(-22), 0, 0),
				accent,
				Enum.Material.Neon,
				nil,
				"VoltAntenna"
			)
		end
	elseif style == "HydroHull" then
		-- Water: twin catamaran pontoon hulls + swept aqua tail fins
		for _, side in ipairs({ -1, 1 }) do
			addBodyPart(bodyFolder, Vector3.new(0.68, 0.58, l * 0.92), CFrame.new(side * (halfW * 0.88), -0.05, -0.1), secondary, Enum.Material.SmoothPlastic, nil, "HydroPontoon")
			addBodyWedge(bodyFolder, Vector3.new(0.66, 0.55, 1.15), CFrame.new(side * (halfW * 0.88), -0.05, -halfL - 0.25), primary, Enum.Material.Glass, "PontoonBow")
			addBodyPart(bodyFolder, Vector3.new(0.12, 0.16, l * 0.75), CFrame.new(side * (halfW + 0.14), 0.12, 0), accent, Enum.Material.Neon, nil, "WaveStrip")
		end
	elseif style == "IronRammer" then
		-- Metal: heavy external roll-cage + diamond-plate side armor
		for _, side in ipairs({ -1, 1 }) do
			addBodyPart(bodyFolder, Vector3.new(0.24, 0.92, 0.24), CFrame.new(side * (w * 0.36), halfH + 0.45, -1.1), secondary, Enum.Material.Metal, nil, "CagePillarF")
			addBodyPart(bodyFolder, Vector3.new(0.24, 0.92, 0.24), CFrame.new(side * (w * 0.36), halfH + 0.45, 0.45), secondary, Enum.Material.Metal, nil, "CagePillarR")
			addBodyPart(bodyFolder, Vector3.new(0.22, 0.22, 1.78), CFrame.new(side * (w * 0.36), halfH + 0.9, -0.32), primary, Enum.Material.Metal, nil, "CageRail")
			addBodyPart(bodyFolder, Vector3.new(0.32, 0.5, l * 0.8), CFrame.new(side * (halfW + 0.1), -0.05, 0), secondary, Enum.Material.DiamondPlate, nil, "SteelSkirt")
		end
		addBodyPart(bodyFolder, Vector3.new(w * 0.78, 0.22, 0.22), CFrame.new(0, halfH + 0.9, 0.45), accent, Enum.Material.Neon, nil, "RollbarBeacon")
	elseif style == "HazardBuggy" then
		-- Toxic: dual glowing chemical side canisters + hazard rear frame
		for _, side in ipairs({ -1, 1 }) do
			addBodyPart(
				bodyFolder,
				Vector3.new(2.2, 0.68, 0.68),
				CFrame.new(side * (halfW + 0.18), 0.22, 0.3) * CFrame.Angles(0, math.rad(90), 0),
				accent,
				Enum.Material.Neon,
				Enum.PartType.Cylinder,
				"AcidCanister"
			)
			for _, zOff in ipairs({ -0.55, 0.3, 1.15 }) do
				addBodyPart(
					bodyFolder,
					Vector3.new(0.18, 0.76, 0.76),
					CFrame.new(side * (halfW + 0.18), 0.22, zOff) * CFrame.Angles(0, math.rad(90), 0),
					primary,
					Enum.Material.Metal,
					Enum.PartType.Cylinder,
					"CanisterClamp"
				)
			end
		end
	elseif style == "OrganicThorn" then
		-- Nature: angled organic side leaf ribs + twin thorn rear spoilers
		for _, side in ipairs({ -1, 1 }) do
			for i = 0, 2 do
				addBodyWedge(
					bodyFolder,
					Vector3.new(0.22, 0.42, 1.05),
					CFrame.new(side * (halfW + 0.14), 0.15, -1.2 + i * 1.15) * CFrame.Angles(0, side * math.rad(-18), 0),
					accent,
					Enum.Material.Grass,
					"LeafRib"
				)
			end
			addBodyWedge(
				bodyFolder,
				Vector3.new(0.22, 0.95, 1.65),
				CFrame.new(side * (halfW * 0.7), halfH + 0.48, halfL - 0.65) * CFrame.Angles(0, 0, side * math.rad(-16)),
				primary,
				Enum.Material.SmoothPlastic,
				"ThornFin"
			)
		end
	elseif style == "PhantomBlade" then
		-- Shadow (Special): razor-low stealth frame + twin sweeping scythe tailfins
		for _, side in ipairs({ -1, 1 }) do
			addBodyWedge(
				bodyFolder,
				Vector3.new(0.18, 1.15, 2.55),
				CFrame.new(side * (halfW + 0.12), halfH + 0.48, halfL - 0.85) * CFrame.Angles(0, 0, side * math.rad(-12)),
				secondary,
				Enum.Material.SmoothPlastic,
				"ScytheFin"
			)
			addBodyPart(bodyFolder, Vector3.new(0.08, 0.12, 2.45), CFrame.new(side * (halfW + 0.22), halfH + 0.55, halfL - 0.85), accent, Enum.Material.Neon, nil, "ShadowEdge")
		end
	elseif style == "PrismHyper" then
		-- Light (Special): radiant golden dorsal prism crest + sweeping light-blade fenders
		addBodyWedge(bodyFolder, Vector3.new(0.32, 0.72, 3.2), CFrame.new(0, halfH + 0.82, 0.25), accent, Enum.Material.Neon, "PrismCrest")
		for _, side in ipairs({ -1, 1 }) do
			addBodyPart(bodyFolder, Vector3.new(0.36, 0.42, l * 0.86), CFrame.new(side * (halfW + 0.08), 0.05, 0), primary, Enum.Material.SmoothPlastic, nil, "HyperFender")
			addBodyPart(bodyFolder, Vector3.new(0.12, 0.14, l * 0.82), CFrame.new(side * (halfW + 0.28), 0.16, 0), accent, Enum.Material.Neon, nil, "PrismBeam")
		end
	elseif style == "OrbitRing" then
		-- Gravity (Special): hovering magnetic stabilizer halo arcing over chassis
		local ringCenter = CFrame.new(0, halfH + 0.65, 0.6) * CFrame.Angles(math.rad(16), 0, 0)
		local segCount = 12
		local ringRadius = halfW + 0.68
		for i = 0, segCount - 1 do
			local angle = (i / segCount) * math.pi * 2
			local segPos = Vector3.new(math.cos(angle) * ringRadius, math.sin(angle) * 0.95, 0)
			addBodyPart(
				bodyFolder,
				Vector3.new(0.18, 0.18, 0.92),
				ringCenter * CFrame.new(segPos) * CFrame.Angles(0, 0, angle),
				accent,
				Enum.Material.Neon,
				nil,
				"GravityHaloSeg"
			)
		end
	elseif style == "ChronoRoadster" then
		-- Chrono (Special): glowing watch-dial bezel & clock hands integrated into rear/top deck
		addBodyPart(
			bodyFolder,
			Vector3.new(0.18, 2.25, 2.25),
			CFrame.new(0, halfH + 0.18, 0.95) * CFrame.Angles(0, 0, math.rad(90)),
			secondary,
			Enum.Material.Metal,
			Enum.PartType.Cylinder,
			"ChronoBezel"
		)
		addBodyPart(
			bodyFolder,
			Vector3.new(0.22, 1.82, 1.82),
			CFrame.new(0, halfH + 0.19, 0.95) * CFrame.Angles(0, 0, math.rad(90)),
			accent,
			Enum.Material.Neon,
			Enum.PartType.Cylinder,
			"ChronoDialGlow"
		)
		addBodyPart(bodyFolder, Vector3.new(0.12, 0.08, 0.78), CFrame.new(0, halfH + 0.34, 0.75), primary, Enum.Material.Metal, nil, "ClockHandLong")
		addBodyPart(bodyFolder, Vector3.new(0.55, 0.08, 0.12), CFrame.new(0.22, halfH + 0.34, 0.95), primary, Enum.Material.Metal, nil, "ClockHandShort")
	elseif style == "RiftSplit" then
		-- Void (Special): split dual-hull prongs with central glowing rift channel + twin portal pylons
		for _, side in ipairs({ -1, 1 }) do
			addBodyWedge(bodyFolder, Vector3.new(0.95, 0.72, 2.15), CFrame.new(side * (halfW * 0.65), 0.15, -halfL + 0.95), primary, Enum.Material.SmoothPlastic, "SplitProng")
			addBodyPart(bodyFolder, Vector3.new(0.24, 1.25, 0.42), CFrame.new(side * (halfW * 0.85), halfH + 0.52, halfL - 0.65), secondary, Enum.Material.Metal, nil, "PortalPylon")
			addBodyPart(bodyFolder, Vector3.new(0.12, 1.05, 0.18), CFrame.new(side * (halfW * 0.72), halfH + 0.52, halfL - 0.65), accent, Enum.Material.Neon, nil, "PylonRiftGlow")
		end
		addBodyPart(bodyFolder, Vector3.new(0.52, 0.32, l * 0.76), CFrame.new(0, halfH * 0.35, -0.35), accent, Enum.Material.Neon, nil, "VoidRiftChannel")
	end
end

function CarBlockoutBuilder.BuildChassis(carId: string): Model?
	local def = CarCatalog.Get(carId)
	if not def then
		return nil
	end

	local model = Instance.new("Model")
	model.Name = def.Id
	model:SetAttribute("CarId", def.Id)
	model:SetAttribute("DisplayName", def.DisplayName)
	model:SetAttribute("Element", def.Element)
	model:SetAttribute("ElementTier", def.Tier)
	model:SetAttribute("BodyStyle", def.BodyStyle)

	local size = def.ChassisSize
	local w = size.X
	local h = size.Y
	local l = size.Z
	local halfW = w * 0.5
	local halfH = h * 0.5
	local halfL = l * 0.5

	-- Physics collision root (sole collidable mass-bearing part in the blockout)
	local chassisRoot = Primitives.CreatePart({
		Name = "ChassisRoot",
		Size = Vector3.new(w, h, l),
		CFrame = CFrame.new(),
		Color = def.SecondaryColor,
		Material = Enum.Material.SmoothPlastic,
		Transparency = 1,
		CanCollide = true,
		Massless = false,
		Anchored = false,
		Parent = model,
	})
	model.PrimaryPart = chassisRoot

	local bodyFolder = Instance.new("Folder")
	bodyFolder.Name = "ChassisBody"
	bodyFolder.Parent = model

	-- Core lower chassis slab
	addBodyPart(bodyFolder, Vector3.new(w, h * 0.55, l * 0.94), CFrame.new(0, -h * 0.18, 0), def.SecondaryColor, Enum.Material.Metal, nil, "Underbody")
	addBodyPart(bodyFolder, Vector3.new(w * 0.92, h * 0.52, l * 0.62), CFrame.new(0, h * 0.14, 0.2), def.PrimaryColor, Enum.Material.SmoothPlastic, nil, "MainDeck")

	-- Sloped front hood wedge (-Z forward)
	addBodyWedge(bodyFolder, Vector3.new(w * 0.88, h * 0.62, l * 0.34), CFrame.new(0, h * 0.16, -halfL + l * 0.17), def.PrimaryColor, Enum.Material.SmoothPlastic, "FrontHood")

	-- Cockpit canopy & tinted windshield
	addBodyWedge(bodyFolder, Vector3.new(w * 0.62, h * 0.64, l * 0.2), CFrame.new(0, halfH + h * 0.24, -l * 0.16), Color3.fromRGB(15, 23, 42), Enum.Material.Glass, "Windshield")
	addBodyPart(bodyFolder, Vector3.new(w * 0.62, h * 0.64, l * 0.16), CFrame.new(0, halfH + h * 0.24, -l * 0.01), def.SecondaryColor, Enum.Material.SmoothPlastic, nil, "CockpitRoof")

	-- Headlights (-Z) & Taillights (+Z)
	for _, side in ipairs({ -1, 1 }) do
		addBodyPart(bodyFolder, Vector3.new(0.68, 0.2, 0.14), CFrame.new(side * (halfW * 0.64), 0.02, -halfL + 0.06), def.AccentColor, Enum.Material.Neon, nil, "Headlight")
		addBodyPart(bodyFolder, Vector3.new(0.74, 0.2, 0.14), CFrame.new(side * (halfW * 0.62), 0.08, halfL - 0.06), Color3.fromRGB(239, 68, 68), Enum.Material.Neon, nil, "Taillight")
		addBodyPart(bodyFolder, Vector3.new(0.14, 0.14, l * 0.72), CFrame.new(side * (halfW + 0.01), -halfH * 0.48, 0), def.AccentColor, Enum.Material.Neon, nil, "UnderglowStrip")
	end

	-- Signature elemental chassis silhouette
	buildSignatureStyle(bodyFolder, def)

	-- Standardized Sockets on ChassisRoot (zero overlap across Armor, Canopy, Core, Engine, and 4 Wheels)
	Primitives.CreateSocket(chassisRoot, "Socket_Armor", CFrame.new(0, -halfH * 0.08, -halfL))
	Primitives.CreateSocket(chassisRoot, "Socket_Core", CFrame.new(0, halfH * 0.72, l * 0.14))
	Primitives.CreateSocket(chassisRoot, "Socket_Engine", CFrame.new(0, halfH * 0.62, l * 0.37))

	local wheelX = halfW + 0.36
	local wheelY = -halfH * 0.38
	local wheelZ = halfL * 0.58
	Primitives.CreateSocket(chassisRoot, "Socket_Tires_FL", CFrame.new(-wheelX, wheelY, -wheelZ))
	Primitives.CreateSocket(chassisRoot, "Socket_Tires_FR", CFrame.new(wheelX, wheelY, -wheelZ))
	Primitives.CreateSocket(chassisRoot, "Socket_Tires_RL", CFrame.new(-wheelX, wheelY, wheelZ))
	Primitives.CreateSocket(chassisRoot, "Socket_Tires_RR", CFrame.new(wheelX, wheelY, wheelZ))

	-- Camera & VFX reference sockets
	Primitives.CreateSocket(chassisRoot, "Socket_FPP", CFrame.new(0, halfH + 0.92, -l * 0.12))
	Primitives.CreateSocket(chassisRoot, "Socket_TPP", CFrame.new(0, halfH + 1.25, l * 0.25))
	Primitives.CreateSocket(chassisRoot, "Socket_Aura", CFrame.new(0, 0, 0))

	Primitives.WeldDescendantsTo(bodyFolder, chassisRoot)
	return model
end

local function mountSubModel(subModel: Model, socket: Attachment, chassisRoot: BasePart, parent: Instance)
	subModel:PivotTo(socket.WorldCFrame)
	subModel.Parent = parent
	Primitives.WeldDescendantsTo(subModel, chassisRoot)
end

function CarBlockoutBuilder.AssembleCar(loadout: Types.CarModLoadout, options: AssembleOptions?): Model?
	local carId = loadout.CarId or Config.DefaultLoadout.CarId
	local carDef = CarCatalog.Get(carId)
	if not carDef then
		return nil
	end

	local carModel = CarBlockoutBuilder.BuildChassis(carId)
	if not carModel or not carModel.PrimaryPart then
		return nil
	end

	local chassisRoot = carModel.PrimaryPart
	local partsFolder = Instance.new("Folder")
	partsFolder.Name = "Parts"
	partsFolder.Parent = carModel

	local useElementAccent = options ~= nil and options.UseElementAccentOnParts == true
	local accentOverride: Color3? = if useElementAccent then carDef.AccentColor else nil

	carModel:SetAttribute("ArmorId", loadout.Armor)
	carModel:SetAttribute("EngineId", loadout.Engine)
	carModel:SetAttribute("TiresId", loadout.Tires)
	carModel:SetAttribute("CoreId", loadout.Core)
	if options and options.OwnerUserId then
		carModel:SetAttribute("OwnerUserId", options.OwnerUserId)
	end

	-- Mount Armor
	local armorSocket = chassisRoot:FindFirstChild("Socket_Armor")
	if armorSocket and armorSocket:IsA("Attachment") then
		local armorModel = PartBlockoutBuilder.BuildPart(loadout.Armor, accentOverride)
		if armorModel then
			armorModel.Name = "Armor"
			mountSubModel(armorModel, armorSocket, chassisRoot, partsFolder)
		end
	end

	-- Mount Engine
	local engineSocket = chassisRoot:FindFirstChild("Socket_Engine")
	if engineSocket and engineSocket:IsA("Attachment") then
		local engineModel = PartBlockoutBuilder.BuildPart(loadout.Engine, accentOverride)
		if engineModel then
			engineModel.Name = "Engine"
			mountSubModel(engineModel, engineSocket, chassisRoot, partsFolder)
		end
	end

	-- Mount Core
	local coreSocket = chassisRoot:FindFirstChild("Socket_Core")
	if coreSocket and coreSocket:IsA("Attachment") then
		local coreModel = PartBlockoutBuilder.BuildPart(loadout.Core, accentOverride)
		if coreModel then
			coreModel.Name = "Core"
			mountSubModel(coreModel, coreSocket, chassisRoot, partsFolder)
		end
	end

	-- Mount 4 Tires into Parts/Tires folder
	local tiresFolder = Instance.new("Folder")
	tiresFolder.Name = "Tires"
	tiresFolder.Parent = partsFolder

	local wheelSockets = {
		{ Name = "Socket_Tires_FL", IsLeft = true, WheelName = "Wheel_FL" },
		{ Name = "Socket_Tires_FR", IsLeft = false, WheelName = "Wheel_FR" },
		{ Name = "Socket_Tires_RL", IsLeft = true, WheelName = "Wheel_RL" },
		{ Name = "Socket_Tires_RR", IsLeft = false, WheelName = "Wheel_RR" },
	}
	for _, wheelSpec in ipairs(wheelSockets) do
		local socket = chassisRoot:FindFirstChild(wheelSpec.Name)
		if socket and socket:IsA("Attachment") then
			local wheelModel = PartBlockoutBuilder.BuildWheel(loadout.Tires, wheelSpec.IsLeft, accentOverride)
			if wheelModel then
				wheelModel.Name = wheelSpec.WheelName
				mountSubModel(wheelModel, socket, chassisRoot, tiresFolder)
			end
		end
	end

	if options and options.Anchored ~= nil then
		Primitives.SetAnchored(carModel, options.Anchored)
	end

	return carModel
end

function CarBlockoutBuilder.GetShowroomLoadout(carId: string): Types.CarModLoadout
	local preset = SHOWROOM_LOADOUTS[carId]
	if preset then
		return {
			CarId = preset.CarId,
			Armor = preset.Armor,
			Engine = preset.Engine,
			Tires = preset.Tires,
			Core = preset.Core,
		}
	end

	return {
		CarId = carId,
		Armor = Config.DefaultLoadout.Armor,
		Engine = Config.DefaultLoadout.Engine,
		Tires = Config.DefaultLoadout.Tires,
		Core = Config.DefaultLoadout.Core,
	}
end

return CarBlockoutBuilder
