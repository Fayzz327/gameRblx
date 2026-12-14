--!strict

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Assets = Shared:WaitForChild("Assets")
local ArenaMapBuilder = require(Assets:WaitForChild("ArenaMapBuilder"))
local AssetShowroomBuilder = require(Assets:WaitForChild("AssetShowroomBuilder"))
local Config = require(Shared:WaitForChild("Config"))
local Remotes = require(Shared:WaitForChild("Remotes"))

Remotes.GetFolder()

local Services = script:WaitForChild("Services")
local VehicleService = require(Services:WaitForChild("VehicleService"))
local CombatService = require(Services:WaitForChild("CombatService"))
local WatchService = require(Services:WaitForChild("WatchService"))
local MatchService = require(Services:WaitForChild("MatchService"))

VehicleService.Init()
CombatService.Init(VehicleService)
WatchService.Init(VehicleService, CombatService)
MatchService.Init()

if Config.Map.EnabledOnStartup then
	ArenaMapBuilder.BuildMap(Config.Map.Origin)
end

if Config.Showroom.EnabledOnStartup then
	AssetShowroomBuilder.BuildShowroom(Config.Showroom.Origin)
end

local function onPlayerAdded(player: Player)
	VehicleService.RegisterPlayer(player)
	MatchService.SyncPlayer(player)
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
