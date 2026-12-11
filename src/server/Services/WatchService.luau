--!strict

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Remotes = require(Shared:WaitForChild("Remotes"))

type VehicleServiceApi = {
	SummonCar: (player: Player) -> boolean,
	RecallCar: (player: Player) -> boolean,
	ActivateBoost: (player: Player) -> boolean,
	ToggleShield: (player: Player) -> boolean,
}

type CombatServiceApi = {
	HandleWeaponFire: (attacker: Player, targetUserId: number?) -> boolean,
}

local WatchService = {}

local vehicleServiceRef: VehicleServiceApi? = nil
local combatServiceRef: CombatServiceApi? = nil
local watchCommandEvent: RemoteEvent? = nil
local lastCommandUseByUserId: { [number]: { [string]: number } } = {}

local function getCooldownDuration(command: string): number?
	local cooldowns = Config.Watch.Cooldowns :: { [string]: number }
	return cooldowns[command]
end

local function onWatchCommand(player: Player, payload: any)
	if not vehicleServiceRef or not combatServiceRef then
		return
	end

	if typeof(payload) ~= "table" then
		return
	end

	local command = payload.Command
	if typeof(command) ~= "string" then
		return
	end

	local cooldown = getCooldownDuration(command)
	if not cooldown then
		return
	end

	local rawTargetUserId = payload.TargetUserId
	if rawTargetUserId ~= nil and typeof(rawTargetUserId) ~= "number" then
		return
	end
	local targetUserId: number? = if typeof(rawTargetUserId) == "number" then rawTargetUserId else nil

	local userId = player.UserId
	local userCooldowns = lastCommandUseByUserId[userId]
	if not userCooldowns then
		userCooldowns = {}
		lastCommandUseByUserId[userId] = userCooldowns
	end

	local now = os.clock()
	local lastUsedAt = userCooldowns[command]
	if lastUsedAt and (now - lastUsedAt) < cooldown then
		return
	end

	userCooldowns[command] = now

	if command == "SummonCar" then
		vehicleServiceRef.SummonCar(player)
	elseif command == "RecallCar" then
		vehicleServiceRef.RecallCar(player)
	elseif command == "ActivateBoost" then
		vehicleServiceRef.ActivateBoost(player)
	elseif command == "ToggleShield" then
		vehicleServiceRef.ToggleShield(player)
	elseif command == "FireWeapon" then
		combatServiceRef.HandleWeaponFire(player, targetUserId)
	end
end

function WatchService.Init(vehicleService: VehicleServiceApi, combatService: CombatServiceApi)
	vehicleServiceRef = vehicleService
	combatServiceRef = combatService
	local event = Remotes.GetEvent(Remotes.RemoteNames.WatchCommand)
	watchCommandEvent = event
	event.OnServerEvent:Connect(onWatchCommand)
end

function WatchService.RemovePlayer(player: Player)
	lastCommandUseByUserId[player.UserId] = nil
end

return WatchService
