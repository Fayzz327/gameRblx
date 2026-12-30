--!strict

--[[
	ArenaMapBuilder.luau
	Builds the playable Anime Watch Car Battle League Dome Arena inside Workspace.PvPArenaMap
	matching the exact circular silhouette, bright pearl-white/silver stadium shell, glowing cyan
	Watch-Dial floor, 4 diagonal Master Podiums + Launch Tunnels, 8 FFA LaunchSpawns, 4 Boost Pads,
	4 Jump Ramps, 12 curved dome ribs, and floating circular Jumbotron Ring of:
	  - docs/concepts/arena_anime/01..04
	  - assets/3d/map/watch_car_arena.glb (1 Blender meter = 3.0 Roblox studs)

	CollectionService Tags applied automatically:
	  - LaunchSpawn   (Attributes: SpawnIndex 1..8, IsPrimary boolean)
	  - MasterPodium  (Attributes: PodiumIndex 1..4, TeamColor string)
	  - BoostPad      (Attributes: PadIndex 1..4, BoostForce number)
	  - JumpRamp      (Attributes: RampIndex 1..4)
	  - ArenaBoundary (Attributes: RadiusStuds number)
]]

local CollectionService = game:GetService("CollectionService")
local Workspace = game:GetService("Workspace")

local Shared = script.Parent.Parent
local Config = require(Shared:WaitForChild("Config"))
local Primitives = require(script.Parent:WaitForChild("BlockoutPrimitives"))

local MAP_FOLDER_NAME = "PvPArenaMap"
local SCALE = 3.0 -- 1 Blender meter = 3.0 Roblox studs (Inner arena diameter = 180 studs)

local COLOR_SHELL_WHITE = Color3.fromRGB(224, 232, 242)
local COLOR_SHELL_SILVER = Color3.fromRGB(168, 180, 198)
local COLOR_STEEL_TRUSS = Color3.fromRGB(78, 92, 112)
local COLOR_STEEL_DARK = Color3.fromRGB(36, 44, 58)
local COLOR_CONCRETE = Color3.fromRGB(186, 194, 206)
local COLOR_SEATS = Color3.fromRGB(68, 78, 94)

local COLOR_TRACK_ASPHALT = Color3.fromRGB(32, 40, 52)
local COLOR_DECK_GUNMETAL = Color3.fromRGB(48, 58, 74)
local COLOR_LANE_WHITE = Color3.fromRGB(182, 194, 210)
local COLOR_RAMP_METAL = Color3.fromRGB(150, 166, 186)

local COLOR_NEON_CYAN = Color3.fromRGB(38, 224, 255)
local COLOR_NEON_GOLD = Color3.fromRGB(255, 198, 46)
local COLOR_NEON_RED = Color3.fromRGB(255, 74, 74)
local COLOR_NEON_ICE = Color3.fromRGB(96, 236, 255)
local COLOR_BARRIER_GLASS = Color3.fromRGB(46, 196, 255)
local COLOR_JUMBO_SCREEN = Color3.fromRGB(20, 112, 196)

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

local function createArcSegments(
	parent: Instance,
	namePrefix: string,
	center: Vector3,
	radius: number,
	thickness: number,
	height: number,
	startDeg: number,
	endDeg: number,
	segments: number,
	color: Color3,
	material: Enum.Material,
	canCollide: boolean,
	transparency: number?,
	tagName: string?
)
	local startRad = math.rad(startDeg)
	local endRad = math.rad(endDeg)
	local totalRad = endRad - startRad
	local step = totalRad / segments
	local segLen = 2 * radius * math.sin(math.abs(step) * 0.5) + thickness * 0.35

	for i = 1, segments do
		local ang = startRad + (i - 0.5) * step
		local px = center.X + math.cos(ang) * radius
		local pz = center.Z + math.sin(ang) * radius
		local cf = CFrame.lookAt(Vector3.new(px, center.Y, pz), Vector3.new(center.X, center.Y, center.Z))
		local part = Primitives.CreatePart({
			Name = string.format("%s_%d", namePrefix, i),
			Size = Vector3.new(segLen, height, thickness),
			CFrame = cf,
			Color = color,
			Material = material,
			Transparency = transparency or 0,
			CanCollide = canCollide,
			Massless = not canCollide,
			Anchored = true,
			Parent = parent,
		})
		if tagName then
			CollectionService:AddTag(part, tagName)
			part:SetAttribute("RadiusStuds", radius)
		end
	end
end

local function buildArenaFloor(parent: Folder, origin: Vector3)
	local floorFolder = Instance.new("Folder")
	floorFolder.Name = "01_ArenaFloor_WatchDial"
	floorFolder.Parent = parent

	-- Outer concrete apron plaza (R = 162 studs)
	createCylinderY(
		floorFolder,
		"StadiumConcreteApron",
		54.0 * SCALE,
		2.0,
		origin + Vector3.new(0, -1.25, 0),
		COLOR_CONCRETE,
		Enum.Material.Concrete,
		true
	)

	-- Outer circular asphalt race loop (R = 92 studs, flush at Y = 0)
	createCylinderY(
		floorFolder,
		"OuterRaceTrack",
		30.8 * SCALE,
		1.8,
		origin + Vector3.new(0, -0.9, 0),
		COLOR_TRACK_ASPHALT,
		Enum.Material.Asphalt,
		true
	)

	-- Inner circular gunmetal Watch-Dial battle deck (R = 61.5 studs, Y = +0.06)
	createCylinderY(
		floorFolder,
		"InnerBattleDeck",
		20.5 * SCALE,
		1.86,
		origin + Vector3.new(0, -0.87, 0),
		COLOR_DECK_GUNMETAL,
		Enum.Material.Metal,
		true
	)

	-- Dashed white lane markings on outer race track (R = 25.3m = 75.9 studs)
	for k = 0, 23 do
		local d0 = k * 15 + 3
		local d1 = k * 15 + 10.5
		createArcSegments(
			floorFolder,
			"LaneDash_" .. tostring(k + 1),
			origin + Vector3.new(0, 0.04, 0),
			25.3 * SCALE,
			1.5,
			0.08,
			d0,
			d1,
			1,
			COLOR_LANE_WHITE,
			Enum.Material.SmoothPlastic,
			false
		)
	end

	-- Giant Center Glowing Cyan Watch-Dial Graphic
	createArcSegments(floorFolder, "WatchDial_Core", origin + Vector3.new(0, 0.10, 0), 3.3 * SCALE, 1.4, 0.10, 0, 360, 24, COLOR_NEON_CYAN, Enum.Material.Neon, false)
	for k = 0, 3 do
		createArcSegments(floorFolder, "WatchDial_MidArc_" .. tostring(k + 1), origin + Vector3.new(0, 0.10, 0), 5.4 * SCALE, 2.0, 0.10, k * 90 + 10, k * 90 + 80, 6, COLOR_NEON_CYAN, Enum.Material.Neon, false)
	end
	createArcSegments(floorFolder, "WatchDial_Outer", origin + Vector3.new(0, 0.10, 0), 9.3 * SCALE, 1.7, 0.10, 0, 360, 36, COLOR_NEON_CYAN, Enum.Material.Neon, false)

	-- 12 Watch Hour Ticks & Radial Tech Circuit Traces
	for k = 0, 11 do
		local ang = math.rad(k * 30)
		local dir = Vector3.new(math.cos(ang), 0, math.sin(ang))
		local cf = CFrame.lookAt(origin + dir * (11.2 * SCALE) + Vector3.new(0, 0.10, 0), origin + Vector3.new(0, 0.10, 0))
		Primitives.CreatePart({
			Name = "WatchDial_Spoke_" .. tostring(k + 1),
			Size = Vector3.new(0.65, 0.08, 6.4 * SCALE),
			CFrame = cf,
			Color = COLOR_NEON_CYAN,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = floorFolder,
		})
	end

	-- Segmented Inner Deck Glowing Cyan Curbs + Diagonal Yellow Hazard Bars
	for q = 0, 3 do
		local base = q * 90
		for _, span in ipairs({ { 12, 34 }, { 56, 78 } }) do
			createArcSegments(
				floorFolder,
				string.format("InnerCurb_Body_%d_%d", q + 1, span[1]),
				origin + Vector3.new(0, 0.65, 0),
				20.3 * SCALE,
				2.0,
				1.3,
				base + span[1],
				base + span[2],
				3,
				COLOR_SHELL_SILVER,
				Enum.Material.Metal,
				true
			)
			createArcSegments(
				floorFolder,
				string.format("InnerCurb_Neon_%d_%d", q + 1, span[1]),
				origin + Vector3.new(0, 1.32, 0),
				20.3 * SCALE,
				0.9,
				0.28,
				base + span[1] + 1,
				base + span[2] - 1,
				3,
				COLOR_NEON_CYAN,
				Enum.Material.Neon,
				false
			)
		end

		-- Diagonal yellow hazard strip behind each Boost Pad
		createArcSegments(
			floorFolder,
			"HazardCurb_" .. tostring(q + 1),
			origin + Vector3.new(0, 0.25, 0),
			20.2 * SCALE,
			1.9,
			0.35,
			base + 38,
			base + 52,
			2,
			COLOR_NEON_GOLD,
			Enum.Material.SmoothPlastic,
			false
		)
	end
end

local function buildBoostPadsAndRamps(parent: Folder, origin: Vector3)
	local propsFolder = Instance.new("Folder")
	propsFolder.Name = "02_BoostPads_JumpRamps"
	propsFolder.Parent = parent

	-- 4 Diagonal Boost Chevron Pads (45, 135, 225, 315 deg)
	local diagAngles = { 45, 135, 225, 315 }
	for idx, deg in ipairs(diagAngles) do
		local ang = math.rad(deg)
		local pos = origin + Vector3.new(math.cos(ang) * 15.2 * SCALE, 0.16, math.sin(ang) * 15.2 * SCALE)
		local cf = CFrame.lookAt(pos, origin + Vector3.new(0, 0.16, 0))

		local pad = Primitives.CreatePart({
			Name = "BoostPad_" .. tostring(idx),
			Size = Vector3.new(3.3 * SCALE, 0.26, 5.4 * SCALE),
			CFrame = cf,
			Color = COLOR_STEEL_DARK,
			Material = Enum.Material.Metal,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = propsFolder,
		})
		CollectionService:AddTag(pad, "BoostPad")
		pad:SetAttribute("PadIndex", idx)
		pad:SetAttribute("BoostForce", 135)

		-- Glowing cyan side borders
		for _, side in ipairs({ -1, 1 }) do
			Primitives.CreatePart({
				Name = "BoostFrame_" .. tostring(idx),
				Size = Vector3.new(0.45, 0.34, 5.4 * SCALE),
				CFrame = cf * CFrame.new(side * 1.55 * SCALE, 0.04, 0),
				Color = COLOR_NEON_CYAN,
				Material = Enum.Material.Neon,
				CanCollide = false,
				Massless = true,
				Anchored = true,
				Parent = propsFolder,
			})
		end

		-- 3 Golden-Yellow Boost Chevrons pointing inward
		for ci = -1, 1 do
			for _, side in ipairs({ -1, 1 }) do
				Primitives.CreatePart({
					Name = string.format("BoostChev_%d_%d", idx, ci + 2),
					Size = Vector3.new(0.95, 0.30, 4.2),
					CFrame = cf * CFrame.new(side * 1.55, 0.08, ci * 4.2) * CFrame.Angles(0, side * math.rad(-38), 0),
					Color = COLOR_NEON_GOLD,
					Material = Enum.Material.Neon,
					CanCollide = false,
					Massless = true,
					Anchored = true,
					Parent = propsFolder,
				})
			end
		end
	end

	-- 4 Cardinal Sleek Low Jump Ramps (0, 90, 180, 270 deg)
	local cardinalAngles = { 0, 90, 180, 270 }
	for idx, deg in ipairs(cardinalAngles) do
		local ang = math.rad(deg)
		local pos = origin + Vector3.new(math.cos(ang) * 20.2 * SCALE, 2.35, math.sin(ang) * 20.2 * SCALE)
		-- Face tangentially CCW around the circuit
		local tangent = Vector3.new(-math.sin(ang), 0, math.cos(ang))
		local cf = CFrame.lookAt(pos, pos + tangent)

		local ramp = Primitives.CreateWedge({
			Name = "JumpRamp_" .. tostring(idx),
			Size = Vector3.new(3.5 * SCALE, 4.65, 6.2 * SCALE),
			CFrame = cf,
			Color = COLOR_RAMP_METAL,
			Material = Enum.Material.Metal,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = propsFolder,
		})
		CollectionService:AddTag(ramp, "JumpRamp")
		ramp:SetAttribute("RampIndex", idx)

		-- Glowing cyan ramp side accents
		for _, side in ipairs({ -1, 1 }) do
			Primitives.CreatePart({
				Name = "JumpRampTrim_" .. tostring(idx),
				Size = Vector3.new(0.35, 0.35, 6.3 * SCALE),
				CFrame = cf * CFrame.new(side * (1.82 * SCALE), 0.1, 0) * CFrame.Angles(math.rad(14), 0, 0),
				Color = COLOR_NEON_CYAN,
				Material = Enum.Material.Neon,
				CanCollide = false,
				Massless = true,
				Anchored = true,
				Parent = propsFolder,
			})
		end
	end
end

local function buildEnergyBarrier(parent: Folder, origin: Vector3)
	local barrierFolder = Instance.new("Folder")
	barrierFolder.Name = "03_EnergyBarrier"
	barrierFolder.Parent = parent

	local rBar = 30.25 * SCALE
	local tunnelGap = 10.0

	for q = 0, 3 do
		local qCenter = q * 90
		local d0 = qCenter - 45 + tunnelGap
		local d1 = qCenter + 45 - tunnelGap
		-- Solid base curb
		createArcSegments(barrierFolder, "BarrierBase_" .. tostring(q + 1), origin + Vector3.new(0, 0.75, 0), rBar, 1.8, 1.5, d0, d1, 6, COLOR_STEEL_DARK, Enum.Material.Metal, true)
		-- Translucent glowing cyan glass shield wall (tagged ArenaBoundary)
		createArcSegments(barrierFolder, "BarrierGlass_" .. tostring(q + 1), origin + Vector3.new(0, 5.8, 0), rBar, 0.55, 8.8, d0, d1, 6, COLOR_BARRIER_GLASS, Enum.Material.Glass, true, 0.55, "ArenaBoundary")
		-- Bright cyan top energy bar
		createArcSegments(barrierFolder, "BarrierTopNeon_" .. tostring(q + 1), origin + Vector3.new(0, 10.45, 0), rBar, 0.8, 0.55, d0, d1, 6, COLOR_NEON_CYAN, Enum.Material.Neon, false)
	end
end

local function buildMasterPodiumsAndSpawns(parent: Folder, origin: Vector3)
	local podiumFolder = Instance.new("Folder")
	podiumFolder.Name = "04_MasterPodiums_8LaunchSpawns"
	podiumFolder.Parent = parent

	-- 4 Diagonal Master Podiums + Launch Tunnels + Primary LaunchSpawns (1..4)
	local podiumSpecs = {
		{ Index = 1, Deg = 135, Label = "Podium NW (Cyan)", TeamColor = "Cyan", PodiumNeon = COLOR_NEON_CYAN, TunnelNeon = COLOR_NEON_CYAN },
		{ Index = 2, Deg = 45, Label = "Podium NE (Red)", TeamColor = "Red", PodiumNeon = COLOR_NEON_RED, TunnelNeon = COLOR_NEON_GOLD },
		{ Index = 3, Deg = 315, Label = "Podium SE (Gold)", TeamColor = "Gold", PodiumNeon = COLOR_NEON_GOLD, TunnelNeon = COLOR_NEON_GOLD },
		{ Index = 4, Deg = 225, Label = "Podium SW (Ice)", TeamColor = "Ice", PodiumNeon = COLOR_NEON_ICE, TunnelNeon = COLOR_NEON_CYAN },
	}

	for _, spec in ipairs(podiumSpecs) do
		local ang = math.rad(spec.Deg)
		local dirOut = Vector3.new(math.cos(ang), 0, math.sin(ang))
		local basePos = origin + dirOut * (32.8 * SCALE)
		local cf = CFrame.lookAt(basePos, origin)

		-- Launch Tunnel piers & lintel
		for _, side in ipairs({ -1, 1 }) do
			Primitives.CreatePart({
				Name = string.format("TunnelPier_%d_%d", spec.Index, side),
				Size = Vector3.new(5.4, 13.0, 15.6),
				CFrame = cf * CFrame.new(side * 12.0, 6.5, -1.8),
				Color = COLOR_SHELL_WHITE,
				Material = Enum.Material.SmoothPlastic,
				CanCollide = true,
				Massless = false,
				Anchored = true,
				Parent = podiumFolder,
			})
			Primitives.CreatePart({
				Name = string.format("TunnelGlow_%d_%d", spec.Index, side),
				Size = Vector3.new(0.6, 10.5, 0.7),
				CFrame = cf * CFrame.new(side * 9.1, 5.8, 5.8),
				Color = spec.TunnelNeon,
				Material = Enum.Material.Neon,
				CanCollide = false,
				Massless = true,
				Anchored = true,
				Parent = podiumFolder,
			})
		end

		-- Tunnel lintel + back shutter
		Primitives.CreatePart({
			Name = "TunnelLintel_" .. tostring(spec.Index),
			Size = Vector3.new(29.4, 3.2, 16.5),
			CFrame = cf * CFrame.new(0, 13.8, -1.8),
			Color = COLOR_SHELL_WHITE,
			Material = Enum.Material.SmoothPlastic,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = podiumFolder,
		})
		Primitives.CreatePart({
			Name = "TunnelTopGlow_" .. tostring(spec.Index),
			Size = Vector3.new(18.8, 0.7, 0.7),
			CFrame = cf * CFrame.new(0, 11.4, 5.8),
			Color = spec.TunnelNeon,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = podiumFolder,
		})
		Primitives.CreatePart({
			Name = "TunnelBackDoor_" .. tostring(spec.Index),
			Size = Vector3.new(19.0, 12.0, 1.5),
			CFrame = cf * CFrame.new(0, 6.0, -10.5),
			Color = COLOR_STEEL_DARK,
			Material = Enum.Material.Metal,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = podiumFolder,
		})

		-- Elevated Master Control Podium Deck (Y = 16.5 studs)
		local deck = Primitives.CreatePart({
			Name = "MasterPodium_" .. tostring(spec.Index),
			Size = Vector3.new(27.6, 2.2, 18.6),
			CFrame = cf * CFrame.new(0, 16.4, -2.5),
			Color = COLOR_SHELL_WHITE,
			Material = Enum.Material.SmoothPlastic,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = podiumFolder,
		})
		CollectionService:AddTag(deck, "MasterPodium")
		deck:SetAttribute("PodiumIndex", spec.Index)
		deck:SetAttribute("TeamColor", spec.TeamColor)

		-- Glowing circular Master standing pad
		createCylinderY(
			podiumFolder,
			"MasterPad_" .. tostring(spec.Index),
			5.4,
			0.35,
			(cf * CFrame.new(0, 17.65, -1.2)).Position,
			spec.PodiumNeon,
			Enum.Material.Neon,
			false
		)

		-- Front glass safety rail + team-colored glowing top bar
		Primitives.CreatePart({
			Name = "PodiumGlass_" .. tostring(spec.Index),
			Size = Vector3.new(23.0, 4.8, 0.4),
			CFrame = cf * CFrame.new(0, 19.9, 6.2),
			Color = spec.PodiumNeon,
			Material = Enum.Material.Glass,
			Transparency = 0.62,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = podiumFolder,
		})
		Primitives.CreatePart({
			Name = "PodiumRailNeon_" .. tostring(spec.Index),
			Size = Vector3.new(23.4, 0.55, 0.65),
			CFrame = cf * CFrame.new(0, 22.5, 6.2),
			Color = spec.PodiumNeon,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = podiumFolder,
		})
		Primitives.CreateLabel(deck, spec.Label, "MASTER PODIUM", spec.PodiumNeon, Vector3.new(0, 8.5, 0))

		-- Primary LaunchSpawn (1..4) right at tunnel mouth facing inward
		local spawnPos = origin + dirOut * (28.5 * SCALE) + Vector3.new(0, 0.5, 0)
		local spawnPart = Primitives.CreatePart({
			Name = "LaunchSpawn_" .. tostring(spec.Index),
			Size = Vector3.new(9.0, 0.4, 13.0),
			CFrame = CFrame.lookAt(spawnPos, origin + Vector3.new(0, 0.5, 0)),
			Color = spec.TunnelNeon,
			Material = Enum.Material.Neon,
			Transparency = 0.72,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = podiumFolder,
		})
		CollectionService:AddTag(spawnPart, "LaunchSpawn")
		spawnPart:SetAttribute("SpawnIndex", spec.Index)
		spawnPart:SetAttribute("IsPrimary", true)
	end

	-- 4 Secondary LaunchSpawns (5..8) at N/S/E/W outer track for FFA 4-8 players!
	local secAngles = { 0, 90, 180, 270 }
	for i, deg in ipairs(secAngles) do
		local spawnIndex = 4 + i
		local ang = math.rad(deg)
		local spawnPos = origin + Vector3.new(math.cos(ang) * 25.5 * SCALE, 0.5, math.sin(ang) * 25.5 * SCALE)
		local tangent = Vector3.new(-math.sin(ang), 0, math.cos(ang))
		local spawnPart = Primitives.CreatePart({
			Name = "LaunchSpawn_" .. tostring(spawnIndex),
			Size = Vector3.new(9.0, 0.4, 13.0),
			CFrame = CFrame.lookAt(spawnPos, spawnPos + tangent),
			Color = COLOR_NEON_CYAN,
			Material = Enum.Material.Neon,
			Transparency = 0.78,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = podiumFolder,
		})
		CollectionService:AddTag(spawnPart, "LaunchSpawn")
		spawnPart:SetAttribute("SpawnIndex", spawnIndex)
		spawnPart:SetAttribute("IsPrimary", false)
	end
end

local function buildStadiumBowlAndDome(parent: Folder, origin: Vector3)
	local stadiumFolder = Instance.new("Folder")
	stadiumFolder.Name = "05_StadiumDome_Jumbotron"
	stadiumFolder.Parent = parent

	-- 2-Tier Curved Bleacher Rings (Lower Tier + Mid Concourse + Upper Tier)
	for tier = 0, 3 do
		local r = (33.0 + tier * 2.1) * SCALE
		local y = (4.2 + tier * 1.45) * SCALE
		for q = 0, 3 do
			local qCenter = q * 90
			createArcSegments(stadiumFolder, string.format("LowerSeats_T%d_Q%d", tier + 1, q + 1), origin + Vector3.new(0, y, 0), r, 6.0, 3.8, qCenter - 32, qCenter + 32, 4, COLOR_SEATS, Enum.Material.Concrete, false)
		end
	end

	-- Mid-Concourse White Ring + Glowing Cyan Accents
	createArcSegments(stadiumFolder, "MidConcourse", origin + Vector3.new(0, 27.0, 0), 38.5 * SCALE, 4.5, 5.2, 0, 360, 24, COLOR_SHELL_WHITE, Enum.Material.SmoothPlastic, false)
	createArcSegments(stadiumFolder, "MidConcourseNeon", origin + Vector3.new(0, 27.2, 0), 37.6 * SCALE, 0.8, 1.1, 0, 360, 24, COLOR_NEON_CYAN, Enum.Material.Neon, false)

	-- Upper Tier Full 360 Seating + Exterior Wall + Cyan Band
	for tier = 0, 3 do
		local r = (40.5 + tier * 1.8) * SCALE
		local y = (11.0 + tier * 1.4) * SCALE
		createArcSegments(stadiumFolder, "UpperSeats_T" .. tostring(tier + 1), origin + Vector3.new(0, y, 0), r, 5.2, 3.6, 0, 360, 24, COLOR_SEATS, Enum.Material.Concrete, false)
	end
	createArcSegments(stadiumFolder, "ExteriorShellWall", origin + Vector3.new(0, 21.0, 0), 48.8 * SCALE, 4.5, 42.0, 0, 360, 24, COLOR_SHELL_WHITE, Enum.Material.SmoothPlastic, true)
	createArcSegments(stadiumFolder, "ExteriorCyanBand", origin + Vector3.new(0, 30.0, 0), 49.8 * SCALE, 1.2, 2.2, 0, 360, 24, COLOR_NEON_CYAN, Enum.Material.Neon, false)

	-- Pearl-White Curved Dome Roof Canopy leaving Wide Open Oculus Sky (R = 41.8..51.0m)
	createArcSegments(stadiumFolder, "DomeRoofOuter", origin + Vector3.new(0, 56.0, 0), 47.4 * SCALE, 18.0, 3.4, 0, 360, 24, COLOR_SHELL_WHITE, Enum.Material.SmoothPlastic, false)
	createArcSegments(stadiumFolder, "DomeRoofInner", origin + Vector3.new(0, 63.5, 0), 43.2 * SCALE, 11.0, 3.0, 0, 360, 24, COLOR_SHELL_WHITE, Enum.Material.SmoothPlastic, false)
	createArcSegments(stadiumFolder, "OculusTrussRing", origin + Vector3.new(0, 63.0, 0), 41.2 * SCALE, 2.6, 3.6, 0, 360, 24, COLOR_STEEL_TRUSS, Enum.Material.Metal, false)

	-- 12 Iconic Pearl-White Curved Armored Buttress Ribs spaced every 30 degrees
	for k = 0, 11 do
		local ang = math.rad(k * 30 + 15)
		local dir = Vector3.new(math.cos(ang), 0, math.sin(ang))
		-- Vertical outer buttress column
		local colPos = origin + dir * (52.0 * SCALE) + Vector3.new(0, 24.0, 0)
		local colCf = CFrame.lookAt(colPos, origin + Vector3.new(0, 24.0, 0))
		Primitives.CreatePart({
			Name = "DomeButtress_" .. tostring(k + 1),
			Size = Vector3.new(6.8, 48.0, 4.6),
			CFrame = colCf,
			Color = COLOR_SHELL_WHITE,
			Material = Enum.Material.SmoothPlastic,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = stadiumFolder,
		})
		Primitives.CreatePart({
			Name = "DomeButtressCyan_" .. tostring(k + 1),
			Size = Vector3.new(2.2, 14.0, 0.7),
			CFrame = colCf * CFrame.new(0, -3.0, -2.4),
			Color = COLOR_NEON_CYAN,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = stadiumFolder,
		})

		-- Curved upper arch arm sweeping inward to wide oculus ring
		local pStart = origin + dir * (51.6 * SCALE) + Vector3.new(0, 47.0, 0)
		local pEnd = origin + dir * (40.8 * SCALE) + Vector3.new(0, 66.0, 0)
		local mid = (pStart + pEnd) * 0.5
		local dist = (pEnd - pStart).Magnitude
		Primitives.CreatePart({
			Name = "DomeRoofRib_" .. tostring(k + 1),
			Size = Vector3.new(6.2, 4.2, dist),
			CFrame = CFrame.lookAt(mid, pEnd),
			Color = COLOR_SHELL_WHITE,
			Material = Enum.Material.SmoothPlastic,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = stadiumFolder,
		})
	end

	-- Floating Circular Holographic Jumbotron Ring suspended overhead
	local jumboY = 67.0
	createArcSegments(stadiumFolder, "JumbotronScreen", origin + Vector3.new(0, jumboY, 0), 9.9 * SCALE, 2.2, 9.2, 0, 360, 24, COLOR_JUMBO_SCREEN, Enum.Material.Neon, false)
	createArcSegments(stadiumFolder, "JumbotronTopRim", origin + Vector3.new(0, jumboY + 5.0, 0), 9.9 * SCALE, 2.8, 1.3, 0, 360, 24, COLOR_STEEL_DARK, Enum.Material.Metal, false)
	createArcSegments(stadiumFolder, "JumbotronBotRim", origin + Vector3.new(0, jumboY - 5.0, 0), 9.9 * SCALE, 2.8, 1.3, 0, 360, 24, COLOR_STEEL_DARK, Enum.Material.Metal, false)
	createArcSegments(stadiumFolder, "JumbotronCyanLine", origin + Vector3.new(0, jumboY, 0), 10.35 * SCALE, 0.4, 0.8, 0, 360, 24, COLOR_NEON_CYAN, Enum.Material.Neon, false)

	-- 4 Thin Steel Suspension Cables
	for idx, deg in ipairs({ 45, 135, 225, 315 }) do
		local ang = math.rad(deg)
		local dir = Vector3.new(math.cos(ang), 0, math.sin(ang))
		local pA = origin + dir * (9.9 * SCALE) + Vector3.new(0, jumboY + 5.0, 0)
		local pB = origin + dir * (40.8 * SCALE) + Vector3.new(0, 64.0, 0)
		Primitives.CreatePart({
			Name = "JumbotronCable_" .. tostring(idx),
			Size = Vector3.new(0.45, 0.45, (pB - pA).Magnitude),
			CFrame = CFrame.lookAt((pA + pB) * 0.5, pB),
			Color = COLOR_STEEL_TRUSS,
			Material = Enum.Material.Metal,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = stadiumFolder,
		})
	end
end

function ArenaMapBuilder.BuildMap(origin: Vector3?): Folder
	local mapOrigin = origin or Config.Map.Origin
	local existing = Workspace:FindFirstChild(MAP_FOLDER_NAME)
	if existing then
		existing:Destroy()
	end

	local root = Instance.new("Folder")
	root.Name = MAP_FOLDER_NAME
	root.Parent = Workspace

	buildArenaFloor(root, mapOrigin)
	buildBoostPadsAndRamps(root, mapOrigin)
	buildEnergyBarrier(root, mapOrigin)
	buildMasterPodiumsAndSpawns(root, mapOrigin)
	buildStadiumBowlAndDome(root, mapOrigin)

	return root
end

return ArenaMapBuilder
