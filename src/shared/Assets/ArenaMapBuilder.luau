--!strict

--[[
	ArenaMapBuilder.luau
	Builds the playable Watch Car PvP Battle Stadium Arena + Lobby Bridge + AFK Watch Charging Zone
	inside Workspace.GameMap, matching the exact layout & proportions of assets/3d/map/watch_car_arena.glb
	(scaled 1 Sculta meter = 3.5 Roblox studs so RC Watch Cars have generous battle room).
]]

local Workspace = game:GetService("Workspace")

local Shared = script.Parent.Parent
local Config = require(Shared:WaitForChild("Config"))
local Primitives = require(script.Parent:WaitForChild("BlockoutPrimitives"))

local MAP_FOLDER_NAME = "GameMap"
local SCALE = 3.5

local COLOR_FLOOR_DARK = Color3.fromRGB(20, 26, 38)
local COLOR_FLOOR_MID = Color3.fromRGB(33, 42, 58)
local COLOR_WALL_METAL = Color3.fromRGB(51, 61, 78)
local COLOR_PODIUM_METAL = Color3.fromRGB(38, 49, 68)
local COLOR_PROP_STEEL = Color3.fromRGB(62, 73, 92)
local COLOR_NEON_CYAN = Color3.fromRGB(28, 224, 255)
local COLOR_NEON_GOLD = Color3.fromRGB(250, 184, 36)
local COLOR_NEON_PURPLE = Color3.fromRGB(174, 64, 255)
local COLOR_BARRIER_GLASS = Color3.fromRGB(36, 174, 245)

local ArenaMapBuilder = {}

local function createCylinderY(
	parent: Instance,
	name: string,
	radius: number,
	height: number,
	position: Vector3,
	color: Color3,
	material: Enum.Material,
	canCollide: boolean
): Part
	-- Roblox Cylinder axis is local X; rotate Z by 90 deg so cylinder stands upright along Y.
	return Primitives.CreatePart({
		Name = name,
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(height, radius * 2, radius * 2),
		CFrame = CFrame.new(position) * CFrame.Angles(0, 0, math.rad(90)),
		Color = color,
		Material = material,
		CanCollide = canCollide,
		Massless = not canCollide,
		Anchored = true,
		Parent = parent,
	})
end

local function createRing(
	parent: Instance,
	namePrefix: string,
	center: Vector3,
	radius: number,
	thickness: number,
	height: number,
	segments: number,
	color: Color3
)
	local segLen = 2 * radius * math.sin(math.pi / segments) + thickness * 0.45
	for i = 1, segments do
		local ang = ((i - 1) / segments) * math.pi * 2
		local px = center.X + math.sin(ang) * radius
		local pz = center.Z + math.cos(ang) * radius
		Primitives.CreatePart({
			Name = string.format("%s_%d", namePrefix, i),
			Size = Vector3.new(segLen, height, thickness),
			CFrame = CFrame.new(px, center.Y, pz) * CFrame.Angles(0, ang, 0),
			Color = color,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = parent,
		})
	end
end

function ArenaMapBuilder.ClearMap()
	local existing = Workspace:FindFirstChild(MAP_FOLDER_NAME)
	if existing then
		existing:Destroy()
	end
end

function ArenaMapBuilder.BuildMap(origin: Vector3?): Folder
	ArenaMapBuilder.ClearMap()

	local baseOrigin = origin or Config.Map.Origin
	local mapFolder = Instance.new("Folder")
	mapFolder.Name = MAP_FOLDER_NAME
	mapFolder.Parent = Workspace

	local stadiumFolder = Instance.new("Folder")
	stadiumFolder.Name = "BattleStadium"
	stadiumFolder.Parent = mapFolder

	local propsFolder = Instance.new("Folder")
	propsFolder.Name = "GameplayProps"
	propsFolder.Parent = mapFolder

	local afkFolder = Instance.new("Folder")
	afkFolder.Name = "AFKWatchChargingZone"
	afkFolder.Parent = mapFolder

	-- 1. Main Battle Stadium Deck (Radius = 26.4m * 3.5 = 92.4 studs)
	local arenaR = 26.0 * SCALE
	local sideCount = 8
	local apothem = arenaR * math.cos(math.pi / sideCount)
	local sideLen = 2 * arenaR * math.sin(math.pi / sideCount)

	createCylinderY(
		stadiumFolder,
		"ArenaBaseDeck",
		arenaR + 1.4,
		3.2,
		baseOrigin + Vector3.new(0, -1.6, 0),
		COLOR_FLOOR_DARK,
		Enum.Material.SmoothPlastic,
		true
	)
	createCylinderY(
		stadiumFolder,
		"ArenaInnerPlate",
		18.6 * SCALE,
		0.4,
		baseOrigin + Vector3.new(0, 0.05, 0),
		COLOR_FLOOR_MID,
		Enum.Material.Metal,
		true
	)

	-- Center Duel Ring, Outer Drift Track Ring, and 4 Crosshair Lane Stripes
	createRing(stadiumFolder, "CenterDuelRing", baseOrigin + Vector3.new(0, 0.28, 0), 6.2 * SCALE, 0.65, 0.22, 32, COLOR_NEON_CYAN)
	createRing(stadiumFolder, "OuterTrackRing", baseOrigin + Vector3.new(0, 0.28, 0), 16.0 * SCALE, 0.55, 0.22, 48, COLOR_NEON_GOLD)

	for _, deg in ipairs({ 0, 45, 90, 135 }) do
		Primitives.CreatePart({
			Name = "LaneStripe_" .. tostring(deg),
			Size = Vector3.new(0.75, 0.16, 28.0 * SCALE),
			CFrame = CFrame.new(baseOrigin + Vector3.new(0, 0.24, 0)) * CFrame.Angles(0, math.rad(deg), 0),
			Color = COLOR_NEON_CYAN,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = stadiumFolder,
		})
	end

	-- 2. Octagonal Perimeter Banked Walls + Energy Barriers + 8 Stadium Towers
	-- Side index 5 (ang = 180 deg -> +Z in Roblox) is the South Gateway Arch toward Lobby Bridge & AFK Zone
	for i = 0, sideCount - 1 do
		local ang = (i / sideCount) * math.pi * 2
		local wx = math.sin(ang) * (apothem - 1.5)
		local wz = -math.cos(ang) * (apothem - 1.5)

		if i == 4 then
			-- South Gateway Arch opening to Lobby Bridge (+Z side)
			for _, side in ipairs({ -1, 1 }) do
				Primitives.CreatePart({
					Name = "GateSideWall_" .. tostring(side),
					Size = Vector3.new(sideLen * 0.28, 8.0, 4.8),
					CFrame = CFrame.new(baseOrigin + Vector3.new(side * 7.4 * SCALE, 4.0, wz)),
					Color = COLOR_WALL_METAL,
					Material = Enum.Material.Metal,
					CanCollide = true,
					Massless = false,
					Anchored = true,
					Parent = stadiumFolder,
				})
				Primitives.CreatePart({
					Name = "GatePillar_" .. tostring(side),
					Size = Vector3.new(5.2, 20.0, 6.4),
					CFrame = CFrame.new(baseOrigin + Vector3.new(side * 4.5 * SCALE, 10.0, wz)),
					Color = COLOR_WALL_METAL,
					Material = Enum.Material.Metal,
					CanCollide = true,
					Massless = false,
					Anchored = true,
					Parent = stadiumFolder,
				})
				Primitives.CreatePart({
					Name = "GatePillarGlow_" .. tostring(side),
					Size = Vector3.new(1.1, 16.5, 6.8),
					CFrame = CFrame.new(baseOrigin + Vector3.new(side * 4.5 * SCALE, 10.2, wz)),
					Color = COLOR_NEON_CYAN,
					Material = Enum.Material.Neon,
					CanCollide = false,
					Massless = true,
					Anchored = true,
					Parent = stadiumFolder,
				})
			end

			local gateArch = Primitives.CreatePart({
				Name = "GateOverheadArch",
				Size = Vector3.new(10.6 * SCALE, 4.2, 6.4),
				CFrame = CFrame.new(baseOrigin + Vector3.new(0, 20.8, wz)),
				Color = COLOR_WALL_METAL,
				Material = Enum.Material.Metal,
				CanCollide = true,
				Massless = false,
				Anchored = true,
				Parent = stadiumFolder,
			})
			Primitives.CreatePart({
				Name = "GateArchNeon",
				Size = Vector3.new(9.2 * SCALE, 1.0, 6.8),
				CFrame = CFrame.new(baseOrigin + Vector3.new(0, 19.1, wz)),
				Color = COLOR_NEON_GOLD,
				Material = Enum.Material.Neon,
				CanCollide = false,
				Massless = true,
				Anchored = true,
				Parent = stadiumFolder,
			})
			Primitives.CreateLabel(
				gateArch,
				"WATCH CAR BATTLE STADIUM",
				"PvP 1v1 • Ranked • FFA 4–8",
				COLOR_NEON_GOLD,
				Vector3.new(0, 5.0, 0)
			)
		else
			local wallCf = CFrame.new(baseOrigin + Vector3.new(wx, 3.85, wz)) * CFrame.Angles(0, -ang, 0)
			Primitives.CreatePart({
				Name = "ArenaWall_" .. tostring(i),
				Size = Vector3.new(sideLen * 0.96, 7.7, 4.6),
				CFrame = wallCf,
				Color = COLOR_WALL_METAL,
				Material = Enum.Material.Metal,
				CanCollide = true,
				Massless = false,
				Anchored = true,
				Parent = stadiumFolder,
			})

			local railX = math.sin(ang) * (apothem - 4.0)
			local railZ = -math.cos(ang) * (apothem - 4.0)
			Primitives.CreatePart({
				Name = "ArenaNeonRail_" .. tostring(i),
				Size = Vector3.new(sideLen * 0.90, 0.8, 0.7),
				CFrame = CFrame.new(baseOrigin + Vector3.new(railX, 5.2, railZ)) * CFrame.Angles(0, -ang, 0),
				Color = COLOR_NEON_CYAN,
				Material = Enum.Material.Neon,
				CanCollide = false,
				Massless = true,
				Anchored = true,
				Parent = stadiumFolder,
			})

			Primitives.CreatePart({
				Name = "EnergyBarrier_" .. tostring(i),
				Size = Vector3.new(sideLen * 0.90, 5.2, 0.55),
				CFrame = CFrame.new(baseOrigin + Vector3.new(wx, 10.2, wz)) * CFrame.Angles(0, -ang, 0),
				Color = COLOR_BARRIER_GLASS,
				Material = Enum.Material.ForceField,
				Transparency = 0.45,
				CanCollide = true,
				Massless = false,
				Anchored = true,
				Parent = stadiumFolder,
			})
		end

		-- Corner Stadium Floodlight Towers & Pylons
		local cAng = ang + (math.pi / sideCount)
		local px = math.sin(cAng) * (arenaR + 1.2)
		local pz = -math.cos(cAng) * (arenaR + 1.2)
		local isTall = (i % 2 == 0)
		local towerH = if isTall then 32.0 else 19.0

		Primitives.CreatePart({
			Name = "StadiumTower_" .. tostring(i),
			Size = Vector3.new(5.6, towerH, 5.6),
			CFrame = CFrame.new(baseOrigin + Vector3.new(px, towerH * 0.5, pz)) * CFrame.Angles(0, -cAng, 0),
			Color = COLOR_WALL_METAL,
			Material = Enum.Material.Metal,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = stadiumFolder,
		})

		if isTall then
			local lx = math.sin(cAng) * (arenaR - 2.6)
			local lz = -math.cos(cAng) * (arenaR - 2.6)
			local lamp = Primitives.CreatePart({
				Name = "FloodlightLamp_" .. tostring(i),
				Size = Vector3.new(8.8, 3.0, 2.0),
				CFrame = CFrame.new(baseOrigin + Vector3.new(lx, towerH - 0.5, lz))
					* CFrame.Angles(0, -cAng, 0)
					* CFrame.Angles(math.rad(-22), 0, 0),
				Color = COLOR_NEON_GOLD,
				Material = Enum.Material.Neon,
				CanCollide = false,
				Massless = true,
				Anchored = true,
				Parent = stadiumFolder,
			})
			local light = Instance.new("PointLight")
			light.Color = Color3.fromRGB(255, 240, 210)
			light.Brightness = 1.8
			light.Range = 60
			light.Parent = lamp
		else
			Primitives.CreatePart({
				Name = "PylonCap_" .. tostring(i),
				Size = Vector3.new(6.0, 1.1, 6.0),
				CFrame = CFrame.new(baseOrigin + Vector3.new(px, towerH + 0.55, pz)) * CFrame.Angles(0, -cAng, 0),
				Color = COLOR_NEON_CYAN,
				Material = Enum.Material.Neon,
				CanCollide = false,
				Massless = true,
				Anchored = true,
				Parent = stadiumFolder,
			})
		end
	end

	-- 3. Three Elevated Watch-Master Podiums (North -Z, East +X, West -X)
	for index, pDeg in ipairs({ 0, 90, 270 }) do
		local rad = math.rad(pDeg)
		local dist = apothem + 3.1 * SCALE
		local mx = math.sin(rad) * dist
		local mz = -math.cos(rad) * dist

		local podiumBase = Primitives.CreatePart({
			Name = "MasterPodium_" .. tostring(index),
			Size = Vector3.new(8.0 * SCALE, 11.8, 4.4 * SCALE),
			CFrame = CFrame.new(baseOrigin + Vector3.new(mx, 5.9, mz)) * CFrame.Angles(0, -rad, 0),
			Color = COLOR_PODIUM_METAL,
			Material = Enum.Material.Metal,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = stadiumFolder,
		})
		Primitives.CreatePart({
			Name = "MasterPodiumRim_" .. tostring(index),
			Size = Vector3.new(8.2 * SCALE, 0.75, 4.6 * SCALE),
			CFrame = CFrame.new(baseOrigin + Vector3.new(mx, 11.9, mz)) * CFrame.Angles(0, -rad, 0),
			Color = COLOR_NEON_GOLD,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = stadiumFolder,
		})
		Primitives.CreatePart({
			Name = "MasterPodiumDeck_" .. tostring(index),
			Size = Vector3.new(7.5 * SCALE, 0.55, 3.9 * SCALE),
			CFrame = CFrame.new(baseOrigin + Vector3.new(mx, 12.15, mz)) * CFrame.Angles(0, -rad, 0),
			Color = COLOR_FLOOR_DARK,
			Material = Enum.Material.SmoothPlastic,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = stadiumFolder,
		})

		local cx = math.sin(rad) * (dist - 1.35 * SCALE)
		local cz = -math.cos(rad) * (dist - 1.35 * SCALE)
		Primitives.CreatePart({
			Name = "MasterConsole_" .. tostring(index),
			Size = Vector3.new(6.6, 4.2, 2.6),
			CFrame = CFrame.new(baseOrigin + Vector3.new(cx, 14.3, cz)) * CFrame.Angles(0, -rad, 0),
			Color = COLOR_WALL_METAL,
			Material = Enum.Material.Metal,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = stadiumFolder,
		})
		Primitives.CreatePart({
			Name = "MasterScreen_" .. tostring(index),
			Size = Vector3.new(5.2, 2.2, 0.45),
			CFrame = CFrame.new(baseOrigin + Vector3.new(cx, 16.2, cz))
				* CFrame.Angles(0, -rad, 0)
				* CFrame.Angles(math.rad(-18), 0, 0),
			Color = COLOR_NEON_CYAN,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = stadiumFolder,
		})
		Primitives.CreateLabel(
			podiumBase,
			"MASTER PODIUM " .. tostring(index),
			"Watch Command Deck",
			COLOR_NEON_CYAN,
			Vector3.new(0, 12.0, 0)
		)
	end

	-- 4. Interactive Arena Props: 4 Boost Pads, 4 Power Orbs, 4 Tactical Jump Ramps
	for i = 0, 3 do
		-- Corner Boost Pads (diagonals)
		local bAng = math.rad(45 + i * 90)
		local bx = math.sin(bAng) * 13.8 * SCALE
		local bz = -math.cos(bAng) * 13.8 * SCALE
		local boostPad = createCylinderY(
			propsFolder,
			"BoostPad_" .. tostring(i + 1),
			2.2 * SCALE,
			0.6,
			baseOrigin + Vector3.new(bx, 0.35, bz),
			COLOR_PROP_STEEL,
			Enum.Material.Metal,
			true
		)
		boostPad:SetAttribute("MapZone", "BoostPad")
		boostPad:SetAttribute("BoostImpulse", 85)
		createRing(propsFolder, "BoostPadRing_" .. tostring(i + 1), baseOrigin + Vector3.new(bx, 0.72, bz), 1.85 * SCALE, 0.4, 0.2, 20, COLOR_NEON_CYAN)

		-- Power Orb Pedestals (cardinals)
		local oAng = math.rad(i * 90)
		local ox = math.sin(oAng) * 10.6 * SCALE
		local oz = -math.cos(oAng) * 10.6 * SCALE
		createCylinderY(
			propsFolder,
			"PowerOrbPad_" .. tostring(i + 1),
			1.4 * SCALE,
			0.8,
			baseOrigin + Vector3.new(ox, 0.45, oz),
			COLOR_PROP_STEEL,
			Enum.Material.Metal,
			true
		)
		createRing(propsFolder, "PowerOrbRing_" .. tostring(i + 1), baseOrigin + Vector3.new(ox, 0.92, oz), 1.15 * SCALE, 0.32, 0.18, 18, COLOR_NEON_PURPLE)
		local orb = Primitives.CreatePart({
			Name = "PowerOrb_" .. tostring(i + 1),
			Shape = Enum.PartType.Ball,
			Size = Vector3.new(5.2, 5.2, 5.2),
			CFrame = CFrame.new(baseOrigin + Vector3.new(ox, 5.8, oz)),
			Color = COLOR_NEON_PURPLE,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = propsFolder,
		})
		orb:SetAttribute("MapZone", "PowerOrb")
		orb:SetAttribute("EnergyGrant", 40)

		-- Tactical Jump Ramps along outer lane
		local rAng = math.rad(22.5 + i * 90)
		local rx = math.sin(rAng) * 19.0 * SCALE
		local rz = -math.cos(rAng) * 19.0 * SCALE
		local rampYaw = -rAng + math.rad(90)
		local ramp = Primitives.CreateWedge({
			Name = "TacticalRamp_" .. tostring(i + 1),
			Size = Vector3.new(3.8 * SCALE, 1.4 * SCALE, 5.2 * SCALE),
			CFrame = CFrame.new(baseOrigin + Vector3.new(rx, 0.7 * SCALE + 0.25, rz)) * CFrame.Angles(0, rampYaw, 0),
			Color = COLOR_PROP_STEEL,
			Material = Enum.Material.Metal,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = propsFolder,
		})
		Primitives.CreatePart({
			Name = "RampGlowLip_" .. tostring(i + 1),
			Size = Vector3.new(3.85 * SCALE, 0.45, 0.65),
			CFrame = ramp.CFrame * CFrame.new(0, 0.7 * SCALE - 0.12, 2.55 * SCALE),
			Color = COLOR_NEON_GOLD,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = propsFolder,
		})
	end

	-- 5. Lobby Bridge + Giant Circular AFK Watch Charging Zone (+Z side)
	local bridgeZ = 29.2 * SCALE
	local afkZ = 43.5 * SCALE

	Primitives.CreatePart({
		Name = "LobbyBridgeDeck",
		Size = Vector3.new(8.2 * SCALE, 2.4, 11.4 * SCALE),
		CFrame = CFrame.new(baseOrigin + Vector3.new(0, -1.1, bridgeZ)),
		Color = COLOR_FLOOR_MID,
		Material = Enum.Material.SmoothPlastic,
		CanCollide = true,
		Massless = false,
		Anchored = true,
		Parent = afkFolder,
	})
	for _, side in ipairs({ -1, 1 }) do
		Primitives.CreatePart({
			Name = "BridgeRail_" .. tostring(side),
			Size = Vector3.new(1.1, 3.0, 11.2 * SCALE),
			CFrame = CFrame.new(baseOrigin + Vector3.new(side * 4.05 * SCALE, 1.6, bridgeZ)),
			Color = COLOR_NEON_CYAN,
			Material = Enum.Material.Neon,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = afkFolder,
		})
	end

	-- Circular Watch-Dial AFK Charging Platform
	local afkCenter = baseOrigin + Vector3.new(0, 0, afkZ)
	local afkPad = createCylinderY(
		afkFolder,
		"AFKWatchBase",
		10.6 * SCALE,
		3.2,
		afkCenter + Vector3.new(0, -1.6, 0),
		COLOR_FLOOR_DARK,
		Enum.Material.SmoothPlastic,
		true
	)
	afkPad:SetAttribute("MapZone", "AfkChargingZone")

	createCylinderY(
		afkFolder,
		"AFKWatchDialFloor",
		9.2 * SCALE,
		0.4,
		afkCenter + Vector3.new(0, 0.05, 0),
		COLOR_FLOOR_MID,
		Enum.Material.Metal,
		true
	)

	createRing(afkFolder, "AFKWatchOuterBezel", afkCenter + Vector3.new(0, 0.75, 0), 9.6 * SCALE, 1.25, 0.9, 48, COLOR_NEON_GOLD)
	createRing(afkFolder, "AFKWatchInnerBezel", afkCenter + Vector3.new(0, 0.45, 0), 6.2 * SCALE, 0.7, 0.4, 36, COLOR_NEON_CYAN)

	-- 12 Watch-Dial Hour Markers
	for h = 0, 11 do
		local ha = (h / 12) * math.pi * 2
		local hx = math.sin(ha) * 8.1 * SCALE
		local hz = -math.cos(ha) * 8.1 * SCALE
		local isCardinal = (h % 3 == 0)
		Primitives.CreatePart({
			Name = "AFKHourTick_" .. tostring(h),
			Size = Vector3.new(if isCardinal then 1.45 else 1.0, 0.4, if isCardinal then 5.4 else 3.3),
			CFrame = CFrame.new(afkCenter + Vector3.new(hx, 0.35, hz)) * CFrame.Angles(0, -ha, 0),
			Color = if isCardinal then COLOR_NEON_GOLD else COLOR_NEON_CYAN,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = afkFolder,
		})
	end

	-- Giant Inlaid Watch Hands & Central Floating AFK Energy Core
	Primitives.CreatePart({
		Name = "AFKClockHandMin",
		Size = Vector3.new(1.25, 0.45, 5.2 * SCALE),
		CFrame = CFrame.new(afkCenter + Vector3.new(0, 0.42, -2.2 * SCALE)),
		Color = COLOR_NEON_CYAN,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Massless = true,
		Anchored = true,
		Parent = afkFolder,
	})
	Primitives.CreatePart({
		Name = "AFKClockHandHr",
		Size = Vector3.new(1.55, 0.45, 3.6 * SCALE),
		CFrame = CFrame.new(afkCenter + Vector3.new(1.45 * SCALE, 0.42, -0.82 * SCALE)) * CFrame.Angles(0, math.rad(-60), 0),
		Color = COLOR_NEON_GOLD,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Massless = true,
		Anchored = true,
		Parent = afkFolder,
	})

	-- Giant Watch Crown Dial Knob on East (+X) side
	Primitives.CreatePart({
		Name = "AFKWatchCrownStem",
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(7.6, 9.4, 9.4),
		CFrame = CFrame.new(afkCenter + Vector3.new(11.3 * SCALE, 0.4, 0)),
		Color = COLOR_PODIUM_METAL,
		Material = Enum.Material.Metal,
		CanCollide = true,
		Massless = false,
		Anchored = true,
		Parent = afkFolder,
	})
	Primitives.CreatePart({
		Name = "AFKWatchCrownCap",
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(1.6, 10.8, 10.8),
		CFrame = CFrame.new(afkCenter + Vector3.new(12.3 * SCALE, 0.4, 0)),
		Color = COLOR_NEON_GOLD,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Massless = true,
		Anchored = true,
		Parent = afkFolder,
	})

	local afkCore = Primitives.CreatePart({
		Name = "AFKWatchEnergyCore",
		Shape = Enum.PartType.Ball,
		Size = Vector3.new(7.4, 7.4, 7.4),
		CFrame = CFrame.new(afkCenter + Vector3.new(0, 7.4, 0)),
		Color = COLOR_NEON_PURPLE,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Massless = true,
		Anchored = true,
		Parent = afkFolder,
	})
	Primitives.CreateLabel(
		afkCore,
		"AFK WATCH CHARGING ZONE",
		"Isi Daya Jam • Drop Part & Koin Langka",
		COLOR_NEON_PURPLE,
		Vector3.new(0, 6.2, 0)
	)

	-- Default Player Spawn facing the Battle Stadium Gateway
	local spawnPad = Instance.new("SpawnLocation")
	spawnPad.Name = "LobbyWatchSpawn"
	spawnPad.Size = Vector3.new(12, 1, 12)
	spawnPad.CFrame = CFrame.new(baseOrigin + Vector3.new(0, 0.6, bridgeZ + 12))
	spawnPad.Anchored = true
	spawnPad.CanCollide = true
	spawnPad.Neutral = true
	spawnPad.Color = COLOR_FLOOR_MID
	spawnPad.Material = Enum.Material.SmoothPlastic
	spawnPad.Parent = afkFolder

	return mapFolder
end

return ArenaMapBuilder
