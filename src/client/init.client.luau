--!strict

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared:WaitForChild("Remotes"))
local Types = require(Shared:WaitForChild("Types"))

local Controllers = script:WaitForChild("Controllers")
local WatchController = require(Controllers:WaitForChild("WatchController"))

local currentMatchSnapshot: Types.MatchSnapshot? = nil

WatchController.Init()

local matchStateEvent = Remotes.GetEvent(Remotes.RemoteNames.MatchStateUpdate)
local combatEvent = Remotes.GetEvent(Remotes.RemoteNames.CombatEvent)

matchStateEvent.OnClientEvent:Connect(function(snapshot: Types.MatchSnapshot)
	local previousPhase = if currentMatchSnapshot then currentMatchSnapshot.Phase else nil
	currentMatchSnapshot = snapshot
	-- TODO(Phase 2): Forward snapshot updates to Watch & Match HUD
	if previousPhase ~= snapshot.Phase then
		print(
			string.format(
				"[Match] Phase=%s Time=%ds Players=%d",
				snapshot.Phase,
				snapshot.TimeRemaining,
				snapshot.PlayerCount
			)
		)
	end
end)

combatEvent.OnClientEvent:Connect(function(payload: Types.CombatEventPayload)
	-- TODO(Phase 2/4): Forward combat feed & hit markers to Watch HUD
	print(
		string.format(
			"[Combat] %s Attacker=%d Target=%d Damage=%d RemainingHP=%d",
			payload.EventType,
			payload.AttackerUserId,
			payload.TargetUserId,
			payload.Damage,
			payload.RemainingHealth
		)
	)
end)
