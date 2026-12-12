--!strict

local Shared = script.Parent.Parent
local PartCatalog = require(Shared:WaitForChild("Catalogs"):WaitForChild("PartCatalog"))
local Types = require(Shared:WaitForChild("Types"))
local Primitives = require(script.Parent:WaitForChild("BlockoutPrimitives"))

local PartBlockoutBuilder = {}

-- Helpers using Roblox coordinates: -Z forward, +X right, +Y up.
local function addPart(
	model: Model,
	size: Vector3,
	localCF: CFrame,
	color: Color3,
	material: Enum.Material?,
	shape: Enum.PartType?,
	name: string?
): Part
	return Primitives.CreatePart({
		Name = name or "Part",
		Size = size,
		CFrame = localCF,
		Color = color,
		Material = material or Enum.Material.Metal,
		Shape = shape,
		Parent = model,
	})
end

local function addWedge(
	model: Model,
	size: Vector3,
	localCF: CFrame,
	color: Color3,
	material: Enum.Material?,
	name: string?
): WedgePart
	return Primitives.CreateWedge({
		Name = name or "Wedge",
		Size = size,
		CFrame = localCF,
		Color = color,
		Material = material or Enum.Material.Metal,
		Parent = model,
	})
end

local function buildArmorGeometry(model: Model, def: Types.PartBlueprint, accent: Color3)
	local primary = def.PrimaryColor
	local style = def.VisualStyle

	if style == "SteelBumper" then
		addPart(model, Vector3.new(3.8, 0.52, 0.55), CFrame.new(0, -0.05, -0.25), primary, Enum.Material.Metal, nil, "MainBar")
		addPart(model, Vector3.new(0.45, 0.58, 0.85), CFrame.new(-1.85, -0.05, 0.1), primary, Enum.Material.Metal, nil, "LeftCap")
		addPart(model, Vector3.new(0.45, 0.58, 0.85), CFrame.new(1.85, -0.05, 0.1), primary, Enum.Material.Metal, nil, "RightCap")
		addPart(model, Vector3.new(2.8, 0.12, 0.15), CFrame.new(0, 0.02, -0.54), accent, Enum.Material.Neon, nil, "TrimStrip")
	elseif style == "BullbarRam" then
		addPart(model, Vector3.new(3.9, 0.45, 0.6), CFrame.new(0, -0.1, -0.28), primary, Enum.Material.DiamondPlate, nil, "BashPlate")
		addPart(model, Vector3.new(3.4, 0.18, 0.18), CFrame.new(0, 0.48, -0.55), primary, Enum.Material.Metal, nil, "TopRail")
		for _, side in ipairs({ -1, 1 }) do
			addWedge(
				model,
				Vector3.new(0.32, 0.82, 0.72),
				CFrame.new(side * 1.15, 0.18, -0.62),
				primary,
				Enum.Material.Metal,
				"RamTusk"
			)
			addPart(
				model,
				Vector3.new(0.14, 0.62, 0.14),
				CFrame.new(side * 1.15, 0.2, -0.98),
				accent,
				Enum.Material.Neon,
				nil,
				"TuskGlow"
			)
		end
	elseif style == "AeroSplitter" then
		addPart(model, Vector3.new(4.3, 0.18, 1.05), CFrame.new(0, -0.32, -0.45), primary, Enum.Material.SmoothPlastic, nil, "AeroLip")
		addPart(model, Vector3.new(4.1, 0.08, 0.12), CFrame.new(0, -0.32, -0.98), accent, Enum.Material.Neon, nil, "LipGlow")
		for _, side in ipairs({ -1, 1 }) do
			addWedge(
				model,
				Vector3.new(0.24, 0.55, 0.95),
				CFrame.new(side * 2.1, -0.05, -0.32) * CFrame.Angles(0, side * math.rad(-14), 0),
				primary,
				Enum.Material.SmoothPlastic,
				"Canard"
			)
			addPart(
				model,
				Vector3.new(0.08, 0.35, 0.65),
				CFrame.new(side * 2.22, -0.02, -0.3),
				accent,
				Enum.Material.Neon,
				nil,
				"CanardTrim"
			)
		end
	elseif style == "SpikedJuggernaut" then
		addWedge(model, Vector3.new(4.2, 0.75, 0.95), CFrame.new(0, 0.02, -0.42), primary, Enum.Material.DiamondPlate, "ArmoredProw")
		addPart(model, Vector3.new(4.4, 0.35, 0.5), CFrame.new(0, -0.22, -0.58), primary, Enum.Material.Metal, nil, "LowerJaw")
		for i = -2, 2 do
			local xPos = i * 0.85
			local zPush = if i == 0 then -1.18 else -1.04
			addWedge(
				model,
				Vector3.new(0.22, 0.32, 0.65),
				CFrame.new(xPos, -0.08, zPush) * CFrame.Angles(math.rad(-20), 0, 0),
				accent,
				Enum.Material.Neon,
				"EnergySpike"
			)
		end
	elseif style == "AegisPrismGuard" then
		addPart(model, Vector3.new(3.6, 0.36, 0.45), CFrame.new(0, -0.05, -0.2), primary, Enum.Material.Metal, nil, "EmitterRail")
		-- Layered floating chevron prism plates
		for _, side in ipairs({ -1, 1 }) do
			local plate = addPart(
				model,
				Vector3.new(1.75, 0.78, 0.16),
				CFrame.new(side * 1.15, 0.08, -0.78) * CFrame.Angles(0, side * math.rad(-24), 0),
				accent,
				Enum.Material.ForceField,
				nil,
				"PrismShield"
			)
			plate.Transparency = 0.25
			addPart(
				model,
				Vector3.new(1.82, 0.1, 0.14),
				CFrame.new(side * 1.15, 0.46, -0.78) * CFrame.Angles(0, side * math.rad(-24), 0),
				accent,
				Enum.Material.Neon,
				nil,
				"ShieldEdgeTop"
			)
			addPart(
				model,
				Vector3.new(1.82, 0.1, 0.14),
				CFrame.new(side * 1.15, -0.3, -0.78) * CFrame.Angles(0, side * math.rad(-24), 0),
				accent,
				Enum.Material.Neon,
				nil,
				"ShieldEdgeBottom"
			)
		end
		addPart(model, Vector3.new(0.45, 0.45, 0.45), CFrame.new(0, 0.08, -0.95), accent, Enum.Material.Neon, Enum.PartType.Ball, "AegisNode")
	end
end

local function buildEngineGeometry(model: Model, def: Types.PartBlueprint, accent: Color3)
	local primary = def.PrimaryColor
	local style = def.VisualStyle

	if style == "InlineTwin" then
		addPart(model, Vector3.new(1.6, 0.55, 1.5), CFrame.new(0, 0.25, 0), primary, Enum.Material.Metal, nil, "EngineBlock")
		for _, side in ipairs({ -1, 1 }) do
			addPart(
				model,
				Vector3.new(0.95, 0.28, 0.28),
				CFrame.new(side * 0.48, 0.22, 0.95) * CFrame.Angles(0, math.rad(90), 0),
				Color3.fromRGB(71, 85, 105),
				Enum.Material.Metal,
				Enum.PartType.Cylinder,
				"ExhaustPipe"
			)
			addPart(
				model,
				Vector3.new(0.12, 0.22, 0.22),
				CFrame.new(side * 0.48, 0.22, 1.44) * CFrame.Angles(0, math.rad(90), 0),
				accent,
				Enum.Material.Neon,
				Enum.PartType.Cylinder,
				"ExhaustTip"
			)
		end
	elseif style == "DriftTurbo" then
		addPart(model, Vector3.new(1.85, 0.48, 1.4), CFrame.new(0, 0.24, 0), primary, Enum.Material.SmoothPlastic, nil, "TurboHousing")
		addPart(
			model,
			Vector3.new(0.7, 0.65, 0.65),
			CFrame.new(0, 0.52, -0.15),
			Color3.fromRGB(148, 163, 184),
			Enum.Material.Metal,
			Enum.PartType.Cylinder,
			"TurboSnail"
		)
		for _, side in ipairs({ -1, 1 }) do
			addPart(
				model,
				Vector3.new(1.15, 0.28, 0.28),
				CFrame.new(side * 0.72, 0.32, 0.95) * CFrame.Angles(math.rad(16), math.rad(90) + side * math.rad(12), 0),
				primary,
				Enum.Material.Metal,
				Enum.PartType.Cylinder,
				"AngledPipe"
			)
			addPart(
				model,
				Vector3.new(0.16, 0.24, 0.24),
				CFrame.new(side * 0.84, 0.46, 1.48) * CFrame.Angles(math.rad(16), math.rad(90) + side * math.rad(12), 0),
				accent,
				Enum.Material.Neon,
				Enum.PartType.Cylinder,
				"NitroTip"
			)
		end
	elseif style == "V8Supercharger" then
		addPart(model, Vector3.new(1.9, 0.65, 1.75), CFrame.new(0, 0.32, 0), primary, Enum.Material.DiamondPlate, nil, "V8Block")
		addPart(model, Vector3.new(1.15, 0.46, 1.25), CFrame.new(0, 0.82, -0.05), Color3.fromRGB(203, 213, 225), Enum.Material.Metal, nil, "BlowerScoop")
		for i = -1, 1 do
			addPart(
				model,
				Vector3.new(0.14, 0.28, 0.28),
				CFrame.new(i * 0.34, 0.84, -0.68) * CFrame.Angles(0, math.rad(90), 0),
				accent,
				Enum.Material.Neon,
				Enum.PartType.Cylinder,
				"ButterflyVent"
			)
		end
		for _, side in ipairs({ -1, 1 }) do
			for j = 0, 1 do
				addPart(
					model,
					Vector3.new(0.9, 0.22, 0.22),
					CFrame.new(side * 1.15, 0.42 + j * 0.24, 0.55) * CFrame.Angles(0, math.rad(90), 0),
					Color3.fromRGB(148, 163, 184),
					Enum.Material.Metal,
					Enum.PartType.Cylinder,
					"HeaderPipe"
				)
			end
		end
	elseif style == "TwinCryoTurbine" then
		addPart(model, Vector3.new(1.6, 0.32, 1.5), CFrame.new(0, 0.18, 0.1), primary, Enum.Material.Metal, nil, "TurbineSpine")
		for _, side in ipairs({ -1, 1 }) do
			addPart(
				model,
				Vector3.new(2.0, 0.78, 0.78),
				CFrame.new(side * 0.85, 0.48, 0.35) * CFrame.Angles(0, math.rad(90), 0),
				primary,
				Enum.Material.Metal,
				Enum.PartType.Cylinder,
				"JetPod"
			)
			addPart(
				model,
				Vector3.new(0.18, 0.62, 0.62),
				CFrame.new(side * 0.85, 0.48, -0.66) * CFrame.Angles(0, math.rad(90), 0),
				accent,
				Enum.Material.Neon,
				Enum.PartType.Cylinder,
				"IntakeRing"
			)
			addPart(
				model,
				Vector3.new(0.22, 0.64, 0.64),
				CFrame.new(side * 0.85, 0.48, 1.38) * CFrame.Angles(0, math.rad(90), 0),
				accent,
				Enum.Material.Neon,
				Enum.PartType.Cylinder,
				"Afterburner"
			)
		end
	elseif style == "SingularityThruster" then
		addPart(model, Vector3.new(2.2, 0.45, 1.4), CFrame.new(0, 0.26, 0.1), primary, Enum.Material.SmoothPlastic, nil, "ThrusterFrame")
		for _, offset in ipairs({ Vector3.new(0, 0.72, 0.75), Vector3.new(-0.92, 0.38, 0.92), Vector3.new(0.92, 0.38, 0.92) }) do
			addPart(
				model,
				Vector3.new(1.15, 0.64, 0.64),
				CFrame.new(offset) * CFrame.Angles(0, math.rad(90), 0),
				primary,
				Enum.Material.Metal,
				Enum.PartType.Cylinder,
				"PlasmaNozzle"
			)
			addPart(
				model,
				Vector3.new(0.2, 0.54, 0.54),
				CFrame.new(offset + Vector3.new(0, 0, 0.6)) * CFrame.Angles(0, math.rad(90), 0),
				accent,
				Enum.Material.Neon,
				Enum.PartType.Cylinder,
				"PlasmaCore"
			)
		end
		addPart(model, Vector3.new(2.7, 0.12, 0.22), CFrame.new(0, 0.95, 0.65), accent, Enum.Material.Neon, nil, "StabilizerHalo")
	end
end

local function buildWheelGeometry(model: Model, def: Types.PartBlueprint, isLeft: boolean, accent: Color3)
	local primary = def.PrimaryColor
	local style = def.VisualStyle
	local outDir = if isLeft then -1 else 1

	if style == "StreetGrip" then
		addPart(model, Vector3.new(0.68, 1.48, 1.48), CFrame.new(), primary, Enum.Material.Rubber, Enum.PartType.Cylinder, "Tire")
		addPart(model, Vector3.new(0.72, 0.88, 0.88), CFrame.new(), accent, Enum.Material.Metal, Enum.PartType.Cylinder, "Rim")
		addPart(model, Vector3.new(0.14, 0.38, 0.38), CFrame.new(outDir * 0.34, 0, 0), Color3.fromRGB(51, 65, 85), Enum.Material.Metal, Enum.PartType.Cylinder, "Hub")
	elseif style == "DriftSlicks" then
		addPart(model, Vector3.new(0.92, 1.42, 1.42), CFrame.new(), primary, Enum.Material.SmoothPlastic, Enum.PartType.Cylinder, "WideSlick")
		addPart(model, Vector3.new(0.96, 0.95, 0.95), CFrame.new(), Color3.fromRGB(30, 41, 59), Enum.Material.Metal, Enum.PartType.Cylinder, "DeepRim")
		addPart(model, Vector3.new(0.12, 1.12, 1.12), CFrame.new(outDir * 0.44, 0, 0), accent, Enum.Material.Neon, Enum.PartType.Cylinder, "DriftGlowRing")
	elseif style == "TerraClawTreads" then
		addPart(model, Vector3.new(0.96, 1.78, 1.78), CFrame.new(), primary, Enum.Material.Rubber, Enum.PartType.Cylinder, "OffroadTire")
		addPart(model, Vector3.new(1.0, 0.96, 0.96), CFrame.new(), Color3.fromRGB(100, 116, 139), Enum.Material.DiamondPlate, Enum.PartType.Cylinder, "ArmoredHub")
		for i = 0, 3 do
			local angle = i * (math.pi / 2)
			addPart(
				model,
				Vector3.new(1.04, 0.28, 1.88),
				CFrame.Angles(angle, 0, 0),
				Color3.fromRGB(28, 25, 23),
				Enum.Material.Rubber,
				nil,
				"TreadLug"
			)
		end
		addPart(model, Vector3.new(0.14, 0.48, 0.48), CFrame.new(outDir * 0.48, 0, 0), accent, Enum.Material.Neon, Enum.PartType.Cylinder, "HubCap")
	elseif style == "HydroAeroBlades" then
		addPart(model, Vector3.new(0.76, 1.56, 1.56), CFrame.new(), primary, Enum.Material.SmoothPlastic, Enum.PartType.Cylinder, "AeroTire")
		addPart(model, Vector3.new(0.8, 1.18, 1.18), CFrame.new(), accent, Enum.Material.Neon, Enum.PartType.Cylinder, "OuterRing")
		addPart(model, Vector3.new(0.84, 0.92, 0.92), CFrame.new(), Color3.fromRGB(15, 23, 42), Enum.Material.Metal, Enum.PartType.Cylinder, "InnerHub")
		for i = 0, 2 do
			local angle = i * (math.pi / 3)
			addPart(
				model,
				Vector3.new(0.14, 0.18, 1.06),
				CFrame.new(outDir * 0.39, 0, 0) * CFrame.Angles(angle, 0, 0),
				Color3.fromRGB(226, 232, 240),
				Enum.Material.Metal,
				nil,
				"TurbineBlade"
			)
		end
	elseif style == "MagLevHoverPods" then
		-- Canted anti-grav hover pod replacing standard wheels
		local cant = CFrame.Angles(0, 0, outDir * math.rad(-22))
		addPart(model, Vector3.new(0.52, 1.5, 1.5), cant, primary, Enum.Material.Metal, Enum.PartType.Cylinder, "HoverHousing")
		addPart(model, Vector3.new(0.24, 1.62, 1.62), cant * CFrame.new(outDir * 0.16, 0, 0), accent, Enum.Material.Neon, Enum.PartType.Cylinder, "MagLevRing")
		addPart(model, Vector3.new(0.32, 0.85, 0.85), cant * CFrame.new(outDir * 0.24, 0, 0), Color3.fromRGB(15, 23, 42), Enum.Material.SmoothPlastic, Enum.PartType.Cylinder, "PodEmitter")
	end
end

local function buildCoreGeometry(model: Model, def: Types.PartBlueprint, accent: Color3)
	local primary = def.PrimaryColor
	local style = def.VisualStyle

	if style == "StandardCell" then
		addPart(model, Vector3.new(1.35, 0.48, 1.35), CFrame.new(0, 0.24, 0), primary, Enum.Material.Metal, nil, "CellBox")
		addPart(model, Vector3.new(1.05, 0.14, 0.3), CFrame.new(0, 0.52, 0), accent, Enum.Material.Neon, nil, "ChargeLed")
		for _, side in ipairs({ -1, 1 }) do
			addPart(model, Vector3.new(0.18, 0.22, 1.15), CFrame.new(side * 0.62, 0.45, 0), Color3.fromRGB(148, 163, 184), Enum.Material.Metal, nil, "Terminal")
		end
	elseif style == "ThermalCoil" then
		addPart(model, Vector3.new(1.5, 0.26, 1.4), CFrame.new(0, 0.13, 0), primary, Enum.Material.Metal, nil, "CoilCradle")
		addPart(model, Vector3.new(1.35, 0.56, 0.56), CFrame.new(0, 0.52, 0), accent, Enum.Material.Neon, Enum.PartType.Cylinder, "ThermalTube")
		for i = -1, 1 do
			addPart(model, Vector3.new(0.14, 0.72, 0.72), CFrame.new(i * 0.42, 0.52, 0), Color3.fromRGB(100, 116, 139), Enum.Material.Metal, Enum.PartType.Cylinder, "HeatSinkFin")
		end
	elseif style == "CryoCapacitor" then
		addPart(model, Vector3.new(1.55, 0.26, 1.55), CFrame.new(0, 0.13, 0), primary, Enum.Material.Metal, nil, "PrismBase")
		for _, side in ipairs({ -1, 1 }) do
			addWedge(
				model,
				Vector3.new(0.55, 0.92, 0.75),
				CFrame.new(side * 0.36, 0.62, 0) * CFrame.Angles(0, side * math.rad(25), side * math.rad(-12)),
				accent,
				Enum.Material.Neon,
				"CryoCrystal"
			)
		end
		addPart(model, Vector3.new(0.32, 0.68, 0.32), CFrame.new(0, 0.56, 0), Color3.fromRGB(224, 242, 254), Enum.Material.Glass, nil, "CrystalSpine")
	elseif style == "VoltOverdriveCore" then
		addPart(model, Vector3.new(1.65, 0.28, 1.5), CFrame.new(0, 0.14, 0), primary, Enum.Material.Metal, nil, "ReactorPad")
		addPart(model, Vector3.new(0.84, 0.84, 0.84), CFrame.new(0, 0.68, 0), accent, Enum.Material.Neon, Enum.PartType.Ball, "VoltSphere")
		for _, side in ipairs({ -1, 1 }) do
			addPart(model, Vector3.new(0.24, 0.98, 0.24), CFrame.new(side * 0.74, 0.66, 0), primary, Enum.Material.Metal, nil, "VoltPylon")
			addPart(model, Vector3.new(0.28, 0.16, 0.28), CFrame.new(side * 0.74, 1.15, 0), accent, Enum.Material.Neon, nil, "PylonTip")
		end
	elseif style == "ChronoRiftReactor" then
		addPart(model, Vector3.new(1.65, 0.26, 1.65), CFrame.new(0, 0.13, 0), primary, Enum.Material.Metal, nil, "GyroPedestal")
		addPart(model, Vector3.new(0.76, 0.76, 0.76), CFrame.new(0, 0.88, 0), accent, Enum.Material.Neon, Enum.PartType.Ball, "SingularityOrb")
		-- Two intersecting tilted gyro-frames around the suspended orb
		for _, rot in ipairs({ CFrame.Angles(math.rad(35), 0, math.rad(28)), CFrame.Angles(math.rad(-35), 0, math.rad(-28)) }) do
			local frameCF = CFrame.new(0, 0.88, 0) * rot
			addPart(model, Vector3.new(1.42, 0.1, 0.14), frameCF * CFrame.new(0, 0.64, 0), accent, Enum.Material.Neon, nil, "GyroTop")
			addPart(model, Vector3.new(1.42, 0.1, 0.14), frameCF * CFrame.new(0, -0.64, 0), accent, Enum.Material.Neon, nil, "GyroBottom")
			addPart(model, Vector3.new(0.14, 1.38, 0.14), frameCF * CFrame.new(-0.68, 0, 0), primary, Enum.Material.Metal, nil, "GyroLeft")
			addPart(model, Vector3.new(0.14, 1.38, 0.14), frameCF * CFrame.new(0.68, 0, 0), primary, Enum.Material.Metal, nil, "GyroRight")
		end
	end
end

function PartBlockoutBuilder.BuildWheel(partId: string, isLeft: boolean, accentOverride: Color3?): Model?
	local def = PartCatalog.Get(partId)
	if not def or def.Slot ~= "Tires" then
		return nil
	end

	local model = Instance.new("Model")
	model.Name = def.Id .. (if isLeft then "_L" else "_R")
	model:SetAttribute("PartId", def.Id)
	model:SetAttribute("Slot", def.Slot)
	model:SetAttribute("Rarity", def.Rarity)

	local mountRoot = Primitives.CreateMountRoot(model, "MountPoint")
	model.PrimaryPart = mountRoot

	local accent = accentOverride or def.AccentColor
	buildWheelGeometry(model, def, isLeft, accent)
	Primitives.WeldDescendantsTo(model, mountRoot)

	return model
end

function PartBlockoutBuilder.BuildPart(partId: string, accentOverride: Color3?): Model?
	local def = PartCatalog.Get(partId)
	if not def then
		return nil
	end

	local model = Instance.new("Model")
	model.Name = def.Id
	model:SetAttribute("PartId", def.Id)
	model:SetAttribute("Slot", def.Slot)
	model:SetAttribute("Rarity", def.Rarity)

	local mountRoot = Primitives.CreateMountRoot(model, "MountPoint")
	model.PrimaryPart = mountRoot

	local accent = accentOverride or def.AccentColor

	if def.Slot == "Armor" then
		buildArmorGeometry(model, def, accent)
	elseif def.Slot == "Engine" then
		buildEngineGeometry(model, def, accent)
	elseif def.Slot == "Core" then
		buildCoreGeometry(model, def, accent)
	elseif def.Slot == "Tires" then
		-- Showroom display pair connected by a clean axle bar
		addPart(model, Vector3.new(2.5, 0.22, 0.22), CFrame.new(0, 0.9, 0), Color3.fromRGB(100, 116, 139), Enum.Material.Metal, nil, "DisplayAxle")
		local leftWheel = PartBlockoutBuilder.BuildWheel(partId, true, accent)
		local rightWheel = PartBlockoutBuilder.BuildWheel(partId, false, accent)
		if leftWheel then
			leftWheel:PivotTo(CFrame.new(-1.35, 0.9, 0))
			leftWheel.Parent = model
		end
		if rightWheel then
			rightWheel:PivotTo(CFrame.new(1.35, 0.9, 0))
			rightWheel.Parent = model
		end
	end

	Primitives.WeldDescendantsTo(model, mountRoot)
	return model
end

return PartBlockoutBuilder
