--!strict

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Types = require(Shared:WaitForChild("Types"))

local MatchService = {}

local currentPhase: Types.MatchPhase = "Lobby"
local timeRemaining: number = Config.Match.LobbyDuration
local matchStateEvent: RemoteEvent? = nil
local loopStarted = false

function MatchService.GetSnapshot(): Types.MatchSnapshot
	return {
		Phase = currentPhase,
		TimeRemaining = timeRemaining,
		PlayerCount = #Players:GetPlayers(),
	}
end

function MatchService.SyncPlayer(player: Player)
	if not matchStateEvent then
		return
	end
	matchStateEvent:FireClient(player, MatchService.GetSnapshot())
end

local function stepMatch()
	local playerCount = #Players:GetPlayers()
	local hasEnoughPlayers = playerCount >= Config.Match.MinPlayers

	if currentPhase == "Lobby" then
		if hasEnoughPlayers then
			timeRemaining = math.max(0, timeRemaining - 1)
			if timeRemaining <= 0 then
				currentPhase = "Countdown"
				timeRemaining = Config.Match.CountdownDuration
			end
		else
			timeRemaining = Config.Match.LobbyDuration
		end
	elseif currentPhase == "Countdown" then
		if not hasEnoughPlayers then
			currentPhase = "Lobby"
			timeRemaining = Config.Match.LobbyDuration
		else
			timeRemaining = math.max(0, timeRemaining - 1)
			if timeRemaining <= 0 then
				currentPhase = "InProgress"
				timeRemaining = Config.Match.RoundDuration
			end
		end
	elseif currentPhase == "InProgress" then
		timeRemaining = math.max(0, timeRemaining - 1)
		if timeRemaining <= 0 or not hasEnoughPlayers then
			currentPhase = "Intermission"
			timeRemaining = Config.Match.IntermissionDuration
		end
	elseif currentPhase == "Intermission" then
		timeRemaining = math.max(0, timeRemaining - 1)
		if timeRemaining <= 0 then
			currentPhase = "Lobby"
			timeRemaining = Config.Match.LobbyDuration
		end
	end
end

function MatchService.Init()
	local event = Remotes.GetEvent(Remotes.RemoteNames.MatchStateUpdate)
	matchStateEvent = event

	if loopStarted then
		return
	end
	loopStarted = true

	task.spawn(function()
		local lastPhase: Types.MatchPhase? = nil
		local lastTime: number? = nil
		local lastCount: number? = nil

		while true do
			stepMatch()
			local snapshot = MatchService.GetSnapshot()
			if
				snapshot.Phase ~= lastPhase
				or snapshot.TimeRemaining ~= lastTime
				or snapshot.PlayerCount ~= lastCount
			then
				lastPhase = snapshot.Phase
				lastTime = snapshot.TimeRemaining
				lastCount = snapshot.PlayerCount
				event:FireAllClients(snapshot)
			end
			task.wait(1)
		end
	end)
end

return MatchService
