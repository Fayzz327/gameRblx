--!strict

--[[
	PvEFarmingMapBuilder.luau
	Builds the playable 4-Tier Level-Gated PvE Farming World inside Workspace.PvEFarmingMap,
	matching docs/concepts/maps/pve_farming_concept.jpg & PlaceConfig.FarmingZones:
	  - Tier 1 (Lv. 1+)  : Street Outskirts   — Minion NPC Aura Jahat
	  - Tier 2 (Lv. 10+) : Neon Industrial    — Elite + Mini-Boss
	  - Tier 3 (Lv. 25+) : Corrupted Highway  — Elite Elemental + Boss
	  - Tier 4 (Lv. 50+) : Abyssal Citadel    — Apex Boss Eclipse/Cosmic

	CollectionService Tags applied automatically:
	  - FarmingZoneBarrier (Attributes: ZoneTier 1..4, MinLevel number, ZoneId string)
	  - NpcSpawnPoint      (Attributes: ZoneTier 1..4, NpcRank "Minion"|"Elite"|"Boss"|"ApexBoss")
	  - ReturnHubPortal    (Attributes: TargetRole "Hub")
]]

local CollectionService = game:GetService("CollectionService")
local Workspace = game:GetService("Workspace")

local Shared = script.Parent.Parent
local PlaceConfig = require(Shared:WaitForChild("PlaceConfig"))
local Primitives = require(script.Parent:WaitForChild("BlockoutPrimitives"))

local MAP_FOLDER_NAME = "PvEFarmingMap"

local PvEFarmingMapBuilder = {}

local function addNpcSpawn(
	parent: Instance,
	name: string,
	pos: Vector3,
	zoneTier: number,
	npcRank: string,
	accent: Color3
)
	local pad = Primitives.CreatePart({
		Name = name,
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(0.45, 11.0, 11.0),
		CFrame = CFrame.new(pos + Vector3.new(0, 0.25, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = accent,
		Material = Enum.Material.Neon,
		Transparency = 0.45,
		CanCollide = false,
		Massless = true,
		Anchored = true,
		Parent = parent,
	})
	CollectionService:AddTag(pad, "NpcSpawnPoint")
	pad:SetAttribute("ZoneTier", zoneTier)
	pad:SetAttribute("NpcRank", npcRank)
end

local function addLevelGateBarrier(
	parent: Instance,
	pos: Vector3,
	zoneTier: number,
	minLevel: number,
	zoneId: string,
	zoneName: string,
	accent: Color3
)
	local gateFolder = Instance.new("Folder")
	gateFolder.Name = string.format("LevelGate_Tier%d", zoneTier)
	gateFolder.Parent = parent

	for _, side in ipairs({ -1, 1 }) do
		Primitives.CreatePart({
			Name = "GatePillar",
			Size = Vector3.new(4.0, 18.0, 4.0),
			CFrame = CFrame.new(pos + Vector3.new(side * 16.0, 9.0, 0)),
			Color = Color3.fromRGB(45, 55, 72),
			Material = Enum.Material.Metal,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = gateFolder,
		})
	end

	Primitives.CreatePart({
		Name = "GateHeader",
		Size = Vector3.new(36.0, 3.4, 4.4),
		CFrame = CFrame.new(pos + Vector3.new(0, 19.5, 0)),
		Color = Color3.fromRGB(220, 228, 238),
		Material = Enum.Material.SmoothPlastic,
		CanCollide = true,
		Massless = false,
		Anchored = true,
		Parent = gateFolder,
	})

	-- Server-validated energy barrier (FarmingZoneGateService checks AccountLevel >= MinLevel!)
	local barrier = Primitives.CreatePart({
		Name = "FarmingZoneBarrier_" .. tostring(zoneTier),
		Size = Vector3.new(28.0, 16.5, 1.4),
		CFrame = CFrame.new(pos + Vector3.new(0, 8.5, 0)),
		Color = accent,
		Material = Enum.Material.ForceField,
		Transparency = 0.35,
		CanCollide = true,
		Massless = false,
		Anchored = true,
		Parent = gateFolder,
	})
	CollectionService:AddTag(barrier, "FarmingZoneBarrier")
	barrier:SetAttribute("ZoneTier", zoneTier)
	barrier:SetAttribute("MinLevel", minLevel)
	barrier:SetAttribute("ZoneId", zoneId)

	Primitives.CreateLabel(
		barrier,
		string.format("TIER %d • %s", zoneTier, string.upper(zoneName)),
		string.format("SYARAT: LEVEL %d+", minLevel),
		accent,
		Vector3.new(0, 12.0, 0)
	)
end

local function buildHighwayBridge(parent: Instance, pStart: Vector3, pEnd: Vector3, roadColor: Color3, railColor: Color3)
	local mid = (pStart + pEnd) * 0.5
	local dist = (pEnd - pStart).Magnitude
	local cf = CFrame.lookAt(mid, pEnd)

	Primitives.CreatePart({
		Name = "HighwayDeck",
		Size = Vector3.new(30, 2.0, dist),
		CFrame = cf * CFrame.new(0, -1.0, 0),
		Color = roadColor,
		Material = Enum.Material.Asphalt,
		CanCollide = true,
		Massless = false,
		Anchored = true,
		Parent = parent,
	})
	for _, side in ipairs({ -1, 1 }) do
		Primitives.CreatePart({
			Name = "HighwayRail",
			Size = Vector3.new(1.2, 2.4, dist),
			CFrame = cf * CFrame.new(side * 15.2, 1.2, 0),
			Color = railColor,
			Material = Enum.Material.Neon,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = parent,
		})
	end
end

function PvEFarmingMapBuilder.BuildMap(origin: Vector3?): Folder
	local mapOrigin = origin or PlaceConfig.StudioOrigins.PvEFarming
	local existing = Workspace:FindFirstChild(MAP_FOLDER_NAME)
	if existing then
		existing:Destroy()
	end

	local root = Instance.new("Folder")
	root.Name = MAP_FOLDER_NAME
	root.Parent = Workspace

	local zoneConfigs = {
		{
			Tier = 1,
			Center = mapOrigin + Vector3.new(0, 0, 0),
			Size = Vector3.new(150, 3, 130),
			FloorColor = Color3.fromRGB(72, 82, 98),
			FloorMat = Enum.Material.Asphalt,
			Spawns = {
				{ Offset = Vector3.new(-36, 0, -24), Rank = "Minion" },
				{ Offset = Vector3.new(36, 0, -24), Rank = "Minion" },
				{ Offset = Vector3.new(-36, 0, 24), Rank = "Minion" },
				{ Offset = Vector3.new(36, 0, 24), Rank = "Minion" },
			},
		},
		{
			Tier = 2,
			Center = mapOrigin + Vector3.new(0, 0, -200),
			Size = Vector3.new(160, 3, 135),
			FloorColor = Color3.fromRGB(56, 62, 74),
			FloorMat = Enum.Material.DiamondPlate,
			Spawns = {
				{ Offset = Vector3.new(-42, 0, -26), Rank = "Elite" },
				{ Offset = Vector3.new(42, 0, -26), Rank = "Elite" },
				{ Offset = Vector3.new(0, 0, 24), Rank = "Boss" },
			},
		},
		{
			Tier = 3,
			Center = mapOrigin + Vector3.new(0, 12, -410),
			Size = Vector3.new(165, 3, 140),
			FloorColor = Color3.fromRGB(40, 32, 46),
			FloorMat = Enum.Material.Slate,
			Spawns = {
				{ Offset = Vector3.new(-45, 0, -22), Rank = "Elite" },
				{ Offset = Vector3.new(45, 0, -22), Rank = "Elite" },
				{ Offset = Vector3.new(0, 0, -36), Rank = "Boss" },
			},
		},
		{
			Tier = 4,
			Center = mapOrigin + Vector3.new(0, 28, -630),
			Size = Vector3.new(175, 3, 175),
			FloorColor = Color3.fromRGB(22, 18, 34),
			FloorMat = Enum.Material.Basalt,
			Spawns = {
				{ Offset = Vector3.new(-44, 0, 20), Rank = "Elite" },
				{ Offset = Vector3.new(44, 0, 20), Rank = "Elite" },
				{ Offset = Vector3.new(0, 0, -18), Rank = "ApexBoss" },
			},
		},
	}

	-- SpawnLocation at Tier 1 entry + Return to Hub Portal
	local entrySpawn = Instance.new("SpawnLocation")
	entrySpawn.Name = "PvEEntrySpawn"
	entrySpawn.Size = Vector3.new(16, 1, 16)
	entrySpawn.CFrame = CFrame.new(mapOrigin + Vector3.new(0, 0.5, 48))
	entrySpawn.Anchored = true
	entrySpawn.Neutral = true
	entrySpawn.Color = Color3.fromRGB(56, 189, 248)
	entrySpawn.Parent = root

	local returnPortal = Primitives.CreatePart({
		Name = "ReturnHubPortal",
		Size = Vector3.new(14, 14, 2),
		CFrame = CFrame.new(mapOrigin + Vector3.new(-42, 7.5, 56)),
		Color = Color3.fromRGB(38, 224, 255),
		Material = Enum.Material.Neon,
		Transparency = 0.35,
		CanCollide = false,
		Massless = true,
		Anchored = true,
		Parent = root,
	})
	CollectionService:AddTag(returnPortal, "ReturnHubPortal")
	returnPortal:SetAttribute("TargetRole", "Hub")
	local retPrompt = Instance.new("ProximityPrompt")
	retPrompt.ActionText = "Kembali ke Hub Lobby"
	retPrompt.ObjectText = "Portal Hub"
	retPrompt.MaxActivationDistance = 16
	retPrompt.Parent = returnPortal
	Primitives.CreateLabel(returnPortal, "KEMBALI KE HUB LOBBY", "Safe Zone • Shop • Gacha • PvP", Color3.fromRGB(38, 224, 255), Vector3.new(0, 9.5, 0))

	-- Build all 4 progressive zones, connecting bridges, level gates, and NPC spawn pads
	for idx, cfg in ipairs(zoneConfigs) do
		local zoneDef = PlaceConfig.GetFarmingZone(cfg.Tier)
		assert(zoneDef ~= nil, "Missing FarmingZoneDef for tier " .. tostring(cfg.Tier))

		local zFolder = Instance.new("Folder")
		zFolder.Name = string.format("Zone_%d_%s", cfg.Tier, zoneDef.Id)
		zFolder.Parent = root

		-- Zone Combat Platform
		if cfg.Tier == 4 then
			-- Circular Abyssal Citadel Boss Arena matching pve_farming_concept.jpg!
			Primitives.CreatePart({
				Name = "CitadelArenaFloor",
				Shape = Enum.PartType.Cylinder,
				Size = Vector3.new(4.0, cfg.Size.X, cfg.Size.X),
				CFrame = CFrame.new(cfg.Center + Vector3.new(0, -2.0, 0)) * CFrame.Angles(0, 0, math.rad(90)),
				Color = cfg.FloorColor,
				Material = cfg.FloorMat,
				CanCollide = true,
				Massless = false,
				Anchored = true,
				Parent = zFolder,
			})
			-- Floating cosmic violet halo ring above Abyssal Citadel
			for seg = 0, 15 do
				local ang = math.rad(seg * 22.5)
				local p = cfg.Center + Vector3.new(math.cos(ang) * 58, 44, math.sin(ang) * 58)
				Primitives.CreatePart({
					Name = "CitadelHalo_" .. tostring(seg + 1),
					Size = Vector3.new(24, 2.4, 4.5),
					CFrame = CFrame.lookAt(p, cfg.Center + Vector3.new(0, 44, 0)),
					Color = zoneDef.AccentColor,
					Material = Enum.Material.Neon,
					CanCollide = false,
					Massless = true,
					Anchored = true,
					Parent = zFolder,
				})
			end
		else
			Primitives.CreatePart({
				Name = "ZoneFloor",
				Size = cfg.Size,
				CFrame = CFrame.new(cfg.Center + Vector3.new(0, -1.5, 0)),
				Color = cfg.FloorColor,
				Material = cfg.FloorMat,
				CanCollide = true,
				Massless = false,
				Anchored = true,
				Parent = zFolder,
			})
		end

		-- Accent perimeter neon strips on left & right edges
		for _, side in ipairs({ -1, 1 }) do
			Primitives.CreatePart({
				Name = "ZoneEdgeGlow",
				Size = Vector3.new(1.6, 1.8, cfg.Size.Z * 0.85),
				CFrame = CFrame.new(cfg.Center + Vector3.new(side * (cfg.Size.X * 0.48), 0.9, 0)),
				Color = zoneDef.AccentColor,
				Material = Enum.Material.Neon,
				CanCollide = true,
				Massless = false,
				Anchored = true,
				Parent = zFolder,
			})
		end

		-- Zone Title Banner Sign
		local sign = Primitives.CreatePart({
			Name = "ZoneSign",
			Size = Vector3.new(2, 2, 2),
			CFrame = CFrame.new(cfg.Center + Vector3.new(0, 14, -cfg.Size.Z * 0.38)),
			Color = zoneDef.AccentColor,
			Transparency = 1,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = zFolder,
		})
		Primitives.CreateLabel(
			sign,
			string.format("TIER %d: %s", cfg.Tier, string.upper(zoneDef.DisplayName)),
			string.format("Level %d+ • NPC Lv.%d-%d", zoneDef.MinLevel, zoneDef.RecommendedMinLevel, zoneDef.RecommendedMaxLevel),
			zoneDef.AccentColor,
			Vector3.new(0, 4, 0)
		)

		-- NPC Spawn Pads
		for sIdx, sp in ipairs(cfg.Spawns) do
			addNpcSpawn(
				zFolder,
				string.format("NpcSpawn_T%d_%s_%d", cfg.Tier, sp.Rank, sIdx),
				cfg.Center + sp.Offset,
				cfg.Tier,
				sp.Rank,
				zoneDef.AccentColor
			)
		end

		-- Connecting Highway Bridge & Level-Gate Energy Barrier from previous zone
		if idx > 1 then
			local prev = zoneConfigs[idx - 1]
			local bridgeStart = prev.Center + Vector3.new(0, 0, -prev.Size.Z * 0.5)
			local bridgeEnd = cfg.Center + Vector3.new(0, 0, cfg.Size.Z * 0.5)
			buildHighwayBridge(zFolder, bridgeStart, bridgeEnd, Color3.fromRGB(48, 56, 70), zoneDef.AccentColor)

			local gatePos = bridgeStart:Lerp(bridgeEnd, 0.5)
			addLevelGateBarrier(
				zFolder,
				gatePos,
				cfg.Tier,
				zoneDef.MinLevel,
				zoneDef.Id,
				zoneDef.DisplayName,
				zoneDef.AccentColor
			)
		end
	end

	return root
end

return PvEFarmingMapBuilder
