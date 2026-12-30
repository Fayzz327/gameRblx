--!strict

--[[
	HubMapBuilder.luau
	Builds the playable Watch Car Hub Lobby City Plaza inside Workspace.HubLobbyMap,
	matching docs/concepts/maps/hub_lobby_concept.jpg:
	  - Center elevated circular Chronometer Watch Charging AFK Plaza (tagged `AfkZone`)
	  - 4 open futuristic white-silver pavilions around the lower ring:
	      1. Gear & Part Shop       (tagged `ShopTerminal`)
	      2. Garage & Fusion Lab    (tagged `GarageTerminal`)
	      3. Gacha Capsule Machine  (tagged `GachaMachine`)
	      4. Redeem Code & Quests   (tagged `RedeemTerminal` + `QuestBoard`)
	  - Back-left Winged Cyan Battle League Stadium Portal (tagged `PvpQueuePortal`)
	  - Back-right Golden-Purple Expedition Portal Gate    (tagged `FarmingPortal` for Tiers 1-4)
	  - Ranked Leaderboard Wall (tagged `LeaderboardWall`) & Safe SpawnLocations
]]

local CollectionService = game:GetService("CollectionService")
local Workspace = game:GetService("Workspace")

local Shared = script.Parent.Parent
local PlaceConfig = require(Shared:WaitForChild("PlaceConfig"))
local Primitives = require(script.Parent:WaitForChild("BlockoutPrimitives"))

local MAP_FOLDER_NAME = "HubLobbyMap"

local COLOR_WHITE = Color3.fromRGB(228, 235, 244)
local COLOR_SILVER = Color3.fromRGB(168, 180, 198)
local COLOR_SLATE = Color3.fromRGB(40, 50, 68)
local COLOR_PLAZA_LIGHT = Color3.fromRGB(208, 218, 232)
local COLOR_CYAN = Color3.fromRGB(36, 220, 255)
local COLOR_GOLD = Color3.fromRGB(250, 192, 42)
local COLOR_PURPLE = Color3.fromRGB(168, 85, 247)
local COLOR_GREEN = Color3.fromRGB(48, 214, 128)

local HubMapBuilder = {}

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

local function buildPavilion(
	parent: Instance,
	name: string,
	title: string,
	subtitle: string,
	cf: CFrame,
	accent: Color3,
	tagName: string
): Part
	local folder = Instance.new("Folder")
	folder.Name = name
	folder.Parent = parent

	-- Sleek raised pavilion floor
	Primitives.CreatePart({
		Name = "BaseDeck",
		Size = Vector3.new(28, 1.4, 20),
		CFrame = cf * CFrame.new(0, 0.7, 0),
		Color = COLOR_WHITE,
		Material = Enum.Material.SmoothPlastic,
		CanCollide = true,
		Massless = false,
		Anchored = true,
		Parent = folder,
	})

	-- Curved-feel sleek roof canopy & twin pillars
	for _, side in ipairs({ -1, 1 }) do
		Primitives.CreatePart({
			Name = "Pillar",
			Size = Vector3.new(2.2, 12, 2.2),
			CFrame = cf * CFrame.new(side * 12, 7.0, -7.5),
			Color = COLOR_SILVER,
			Material = Enum.Material.Metal,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = folder,
		})
		Primitives.CreatePart({
			Name = "PillarGlow",
			Size = Vector3.new(0.45, 9.6, 0.45),
			CFrame = cf * CFrame.new(side * 12, 7.0, -6.2),
			Color = accent,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = folder,
		})
	end

	Primitives.CreatePart({
		Name = "CanopyRoof",
		Size = Vector3.new(30, 1.8, 16),
		CFrame = cf * CFrame.new(0, 13.4, -2.0),
		Color = COLOR_WHITE,
		Material = Enum.Material.SmoothPlastic,
		CanCollide = true,
		Massless = false,
		Anchored = true,
		Parent = folder,
	})
	Primitives.CreatePart({
		Name = "CanopyAccent",
		Size = Vector3.new(26, 0.5, 0.6),
		CFrame = cf * CFrame.new(0, 13.4, 6.2),
		Color = accent,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Massless = true,
		Anchored = true,
		Parent = folder,
	})

	-- Interactive Terminal Counter (tagged for GPT's Hub Services!)
	local terminal = Primitives.CreatePart({
		Name = tagName,
		Size = Vector3.new(10, 4.2, 4.2),
		CFrame = cf * CFrame.new(0, 3.5, -2.0),
		Color = COLOR_SLATE,
		Material = Enum.Material.Metal,
		CanCollide = true,
		Massless = false,
		Anchored = true,
		Parent = folder,
	})
	CollectionService:AddTag(terminal, tagName)

	-- Holographic screen above counter
	Primitives.CreatePart({
		Name = "HoloDisplay",
		Size = Vector3.new(8.6, 3.6, 0.3),
		CFrame = cf * CFrame.new(0, 7.6, -2.0),
		Color = accent,
		Material = Enum.Material.Neon,
		Transparency = 0.35,
		CanCollide = false,
		Massless = true,
		Anchored = true,
		Parent = folder,
	})

	-- ProximityPrompt ready for Hub UI integration
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = "Buka " .. title
	prompt.ObjectText = subtitle
	prompt.MaxActivationDistance = 14
	prompt.HoldDuration = 0
	prompt.Parent = terminal

	Primitives.CreateLabel(terminal, title, subtitle, accent, Vector3.new(0, 6.2, 0))
	return terminal
end

local function buildPortalArch(
	parent: Instance,
	name: string,
	title: string,
	subtitle: string,
	cf: CFrame,
	primaryColor: Color3,
	accentColor: Color3,
	tagName: string,
	attributes: { [string]: any }
): Part
	local folder = Instance.new("Folder")
	folder.Name = name
	folder.Parent = parent

	-- Raised portal platform
	Primitives.CreatePart({
		Name = "PortalDeck",
		Size = Vector3.new(40, 2.2, 26),
		CFrame = cf * CFrame.new(0, 1.1, 0),
		Color = COLOR_WHITE,
		Material = Enum.Material.SmoothPlastic,
		CanCollide = true,
		Massless = false,
		Anchored = true,
		Parent = folder,
	})

	-- Twin sci-fi portal pillars & monumental header arch
	for _, side in ipairs({ -1, 1 }) do
		Primitives.CreatePart({
			Name = "ArchPillar",
			Size = Vector3.new(5.0, 22, 5.4),
			CFrame = cf * CFrame.new(side * 12.5, 13.0, 0),
			Color = primaryColor,
			Material = Enum.Material.SmoothPlastic,
			CanCollide = true,
			Massless = false,
			Anchored = true,
			Parent = folder,
		})
		Primitives.CreatePart({
			Name = "ArchWing",
			Size = Vector3.new(10.0, 4.2, 2.4),
			CFrame = cf * CFrame.new(side * 19.0, 12.0, 0) * CFrame.Angles(0, 0, side * math.rad(22)),
			Color = COLOR_WHITE,
			Material = Enum.Material.SmoothPlastic,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = folder,
		})
		Primitives.CreatePart({
			Name = "ArchNeon",
			Size = Vector3.new(0.8, 19.5, 0.9),
			CFrame = cf * CFrame.new(side * 9.8, 12.8, 2.6),
			Color = accentColor,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Massless = true,
			Anchored = true,
			Parent = folder,
		})
	end

	Primitives.CreatePart({
		Name = "ArchHeader",
		Size = Vector3.new(31.0, 4.6, 5.8),
		CFrame = cf * CFrame.new(0, 24.5, 0),
		Color = primaryColor,
		Material = Enum.Material.SmoothPlastic,
		CanCollide = true,
		Massless = false,
		Anchored = true,
		Parent = folder,
	})

	-- Glowing holographic portal field (trigger part)
	local portalTrigger = Primitives.CreatePart({
		Name = tagName,
		Size = Vector3.new(19.5, 20.0, 2.0),
		CFrame = cf * CFrame.new(0, 12.2, 0),
		Color = accentColor,
		Material = Enum.Material.Neon,
		Transparency = 0.45,
		CanCollide = false,
		Massless = true,
		Anchored = true,
		Parent = folder,
	})
	CollectionService:AddTag(portalTrigger, tagName)
	for key, val in pairs(attributes) do
		portalTrigger:SetAttribute(key, val)
	end

	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = "Masuk " .. title
	prompt.ObjectText = subtitle
	prompt.MaxActivationDistance = 18
	prompt.HoldDuration = 0
	prompt.Parent = portalTrigger

	Primitives.CreateLabel(portalTrigger, title, subtitle, accentColor, Vector3.new(0, 12.0, 0))
	return portalTrigger
end

function HubMapBuilder.BuildMap(origin: Vector3?): Folder
	local mapOrigin = origin or PlaceConfig.StudioOrigins.Hub
	local existing = Workspace:FindFirstChild(MAP_FOLDER_NAME)
	if existing then
		existing:Destroy()
	end

	local root = Instance.new("Folder")
	root.Name = MAP_FOLDER_NAME
	root.Parent = Workspace

	-- 1. Main Circular Hub City Plaza Floor (R = 135 studs)
	createCylinderY(root, "HubMainPlaza", 135, 3.0, mapOrigin + Vector3.new(0, -1.5, 0), COLOR_PLAZA_LIGHT, Enum.Material.SmoothPlastic, true)
	createCylinderY(root, "HubOuterRim", 138, 2.2, mapOrigin + Vector3.new(0, -1.9, 0), COLOR_SLATE, Enum.Material.Metal, true)

	-- 2. Center Elevated Chronometer Watch Charging AFK Plaza (tagged `AfkZone`)
	local afkFolder = Instance.new("Folder")
	afkFolder.Name = "01_Center_AfkWatchPlaza"
	afkFolder.Parent = root

	createCylinderY(afkFolder, "AfkLowerStep", 36, 1.4, mapOrigin + Vector3.new(0, 0.7, 0), COLOR_WHITE, Enum.Material.SmoothPlastic, true)
	local afkPad = createCylinderY(afkFolder, "AfkWatchDialPad", 28, 1.4, mapOrigin + Vector3.new(0, 1.9, 0), COLOR_SLATE, Enum.Material.Metal, true)
	CollectionService:AddTag(afkPad, "AfkZone")
	afkPad:SetAttribute("RadiusStuds", 28)
	afkPad:SetAttribute("TickSeconds", 30)

	createCylinderY(afkFolder, "AfkGoldBezel", 29.2, 0.45, mapOrigin + Vector3.new(0, 2.55, 0), COLOR_GOLD, Enum.Material.Neon, false)
	createCylinderY(afkFolder, "AfkInnerCyanDial", 13.5, 0.25, mapOrigin + Vector3.new(0, 2.68, 0), COLOR_CYAN, Enum.Material.Neon, false)
	Primitives.CreateLabel(afkPad, "AFK WATCH CHARGING SPOT", "Stay inside for Coins & Rare Drops", COLOR_GOLD, Vector3.new(0, 10.5, 0))

	-- SpawnLocation directly in front of the central plaza (safe Hub spawn!)
	local spawnLoc = Instance.new("SpawnLocation")
	spawnLoc.Name = "HubSpawnLocation"
	spawnLoc.Size = Vector3.new(16, 1, 16)
	spawnLoc.CFrame = CFrame.new(mapOrigin + Vector3.new(0, 0.5, 58))
	spawnLoc.Anchored = true
	spawnLoc.Neutral = true
	spawnLoc.Color = COLOR_CYAN
	spawnLoc.Material = Enum.Material.SmoothPlastic
	spawnLoc.Transparency = 0.25
	spawnLoc.Parent = root

	-- 3. Four Core Hub Pavilions (matching hub_lobby_concept.jpg)
	local pavFolder = Instance.new("Folder")
	pavFolder.Name = "02_Hub_Pavilions"
	pavFolder.Parent = root

	-- West: Gear & Part Shop
	buildPavilion(
		pavFolder,
		"ShopPavilion",
		"GEAR & PART SHOP",
		"Beli Watch, Armor, Engine, Tires & Core",
		CFrame.lookAt(mapOrigin + Vector3.new(-74, 0, 14), mapOrigin),
		COLOR_CYAN,
		"ShopTerminal"
	)

	-- South-West: Garage, Synergy & Fusion/Evolve Lab
	buildPavilion(
		pavFolder,
		"GaragePavilion",
		"GARAGE & FUSION LAB",
		"Rakit 4 Part, Sinergi, Evolve & Fusion",
		CFrame.lookAt(mapOrigin + Vector3.new(-36, 0, 82), mapOrigin),
		COLOR_GREEN,
		"GarageTerminal"
	)

	-- South-East: Gacha Capsule Machine (Normal & Lucky Spin)
	buildPavilion(
		pavFolder,
		"GachaPavilion",
		"ELEMENT GACHA",
		"Normal Spin & Lucky Spin (Pity Transparan)",
		CFrame.lookAt(mapOrigin + Vector3.new(36, 0, 82), mapOrigin),
		COLOR_GOLD,
		"GachaMachine"
	)

	-- East: Redeem Code & Mission Terminal
	local redeemTerm = buildPavilion(
		pavFolder,
		"RedeemQuestPavilion",
		"REDEEM CODE & QUESTS",
		"Klaim Kode Hadiah & Misi Harian/Khusus",
		CFrame.lookAt(mapOrigin + Vector3.new(74, 0, 14), mapOrigin),
		COLOR_PURPLE,
		"RedeemTerminal"
	)
	CollectionService:AddTag(redeemTerm, "QuestBoard")

	-- 4. North Mode-Selection Portals (PvP Battle League & PvE Farming Expedition)
	local portalFolder = Instance.new("Folder")
	portalFolder.Name = "03_Mode_Portals"
	portalFolder.Parent = root

	-- Back-Left (NW): PvP Battle League Stadium Queue Portal (Casual, Ranked, FFA 4-8)
	buildPortalArch(
		portalFolder,
		"PvpBattleLeaguePortal",
		"PVP BATTLE LEAGUE",
		"Casual 1v1/2v2 • Ranked • Arena FFA (4-8)",
		CFrame.lookAt(mapOrigin + Vector3.new(-52, 0, -78), mapOrigin),
		COLOR_WHITE,
		COLOR_CYAN,
		"PvpQueuePortal",
		{
			TargetRole = "PvPArena",
			Modes = "Casual1v1,Casual2v2,Ranked,FFA",
		}
	)

	-- Back-Right (NE): PvE Farming World Portal (4 Level-Gated Tiers: Lv.1+, 10+, 25+, 50+)
	buildPortalArch(
		portalFolder,
		"PveFarmingPortal",
		"PVE FARMING WORLD",
		"Buruan NPC Aura Jahat • Tier 1 (Lv.1+) s.d. Tier 4 (Lv.50+)",
		CFrame.lookAt(mapOrigin + Vector3.new(52, 0, -78), mapOrigin),
		COLOR_GOLD,
		COLOR_PURPLE,
		"FarmingPortal",
		{
			TargetRole = "PvEFarming",
			MinLevel = 1,
			ZoneTier = 1,
		}
	)

	-- Center-North: Ranked Leaderboard Monument
	local lbPart = Primitives.CreatePart({
		Name = "LeaderboardWall",
		Size = Vector3.new(26, 15, 2.2),
		CFrame = CFrame.new(mapOrigin + Vector3.new(0, 8.5, -96)),
		Color = COLOR_SLATE,
		Material = Enum.Material.Metal,
		CanCollide = true,
		Massless = false,
		Anchored = true,
		Parent = portalFolder,
	})
	CollectionService:AddTag(lbPart, "LeaderboardWall")
	Primitives.CreateLabel(lbPart, "WATCH CAR RANKED LEADERBOARD", "Top Masters • Musim Saat Ini", COLOR_GOLD, Vector3.new(0, 10.0, 0))

	return root
end

return HubMapBuilder
