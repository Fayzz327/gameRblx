--!strict

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Assets = Shared:WaitForChild("Assets")
local ArenaMapBuilder = require(Assets:WaitForChild("ArenaMapBuilder"))
local HubMapBuilder = require(Assets:WaitForChild("HubMapBuilder"))
local PvEFarmingMapBuilder = require(Assets:WaitForChild("PvEFarmingMapBuilder"))
local AssetShowroomBuilder = require(Assets:WaitForChild("AssetShowroomBuilder"))
local Config = require(Shared:WaitForChild("Config"))
local PlaceConfig = require(Shared:WaitForChild("PlaceConfig"))
local Remotes = require(Shared:WaitForChild("Remotes"))

Remotes.GetFolder()

local serverRole = PlaceConfig.GetCurrentRole()
Workspace:SetAttribute("ServerRole", serverRole)
print(string.format("[gameRblx] Bootstrapping server with ServerRole = %s (PlaceId=%d)", serverRole, game.PlaceId))

local Services = script:WaitForChild("Services")
local VehicleService = require(Services:WaitForChild("VehicleService"))
local CombatService = require(Services:WaitForChild("CombatService"))
local WatchService = require(Services:WaitForChild("WatchService"))
local MatchService = require(Services:WaitForChild("MatchService"))

-- Core services active in all Places
VehicleService.Init()
CombatService.Init(VehicleService)
WatchService.Init(VehicleService, CombatService)

-- Match countdown loop ONLY runs inside PvPArena (never forces Hub Lobby or PvE players into PvP!)
if serverRole == "PvPArena" then
	MatchService.Init()
end

-- Build playable maps conditionally (skips overwriting if a custom Studio/GLB map folder already exists)
if Config.Map.EnabledOnStartup then
	if serverRole == "Hub" then
		if not Workspace:FindFirstChild("HubLobbyMap") then
			HubMapBuilder.BuildMap(Config.Map.Origin)
		end
	elseif serverRole == "PvPArena" then
		if not Workspace:FindFirstChild("PvPArenaMap") then
			ArenaMapBuilder.BuildMap(Config.Map.Origin)
		end
	elseif serverRole == "PvEFarming" then
		if not Workspace:FindFirstChild("PvEFarmingMap") then
			PvEFarmingMapBuilder.BuildMap(Config.Map.Origin)
		end
	end

	-- Optional Studio showcase: inspect all 3 Places side-by-side in one Studio run
	if RunService:IsStudio() and PlaceConfig.StudioBuildAllMaps then
		if serverRole ~= "Hub" and not Workspace:FindFirstChild("HubLobbyMap") then
			HubMapBuilder.BuildMap(PlaceConfig.StudioOrigins.Hub)
		end
		if serverRole ~= "PvPArena" and not Workspace:FindFirstChild("PvPArenaMap") then
			ArenaMapBuilder.BuildMap(PlaceConfig.StudioOrigins.PvPArena)
		end
		if serverRole ~= "PvEFarming" and not Workspace:FindFirstChild("PvEFarmingMap") then
			PvEFarmingMapBuilder.BuildMap(PlaceConfig.StudioOrigins.PvEFarming)
		end
	end
end

if Config.Showroom.EnabledOnStartup and serverRole == "Hub" then
	AssetShowroomBuilder.BuildShowroom(Config.Showroom.Origin)
end

local function onPlayerAdded(player: Player)
	VehicleService.RegisterPlayer(player)
	if serverRole == "PvPArena" then
		MatchService.SyncPlayer(player)
	end
end

Players.PlayerAdded:Connect(onPlayerAdded)
for _, existingPlayer in ipairs(Players:GetPlayers()) do
	onPlayerAdded(existingPlayer)
end

Players.PlayerRemoving:Connect(function(player: Player)
	WatchService.RemovePlayer(player)
	VehicleService.UnregisterPlayer(player)
end)

RunService.Heartbeat:Connect(function(dt: number)
	VehicleService.Step(dt)
end)
