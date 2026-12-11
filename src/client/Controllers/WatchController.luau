--!strict

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Types = require(Shared:WaitForChild("Types"))

local WatchController = {}

local localCarState: Types.CarRuntimeState? = nil
local lastCommandSentAt: { [string]: number } = {}
local watchCommandEvent: RemoteEvent? = nil
local carStateEvent: RemoteEvent? = nil
local initialized = false

function WatchController.GetCarState(): Types.CarRuntimeState?
	return localCarState
end

function WatchController.SendCommand(
	command: Types.WatchCommandType,
	extra: { TargetUserId: number? }?
): boolean
	if not watchCommandEvent then
		return false
	end

	local cooldowns = Config.Watch.Cooldowns :: { [string]: number }
	local cooldown = cooldowns[command]
	if not cooldown then
		return false
	end

	local now = os.clock()
	local lastSent = lastCommandSentAt[command]
	if lastSent and (now - lastSent) < cooldown then
		return false
	end

	lastCommandSentAt[command] = now

	local payload: Types.WatchCommandPayload = {
		Command = command,
		TargetUserId = if extra then extra.TargetUserId else nil,
	}
	watchCommandEvent:FireServer(payload)
	return true
end

local function onInputBegan(input: InputObject, gameProcessedEvent: boolean)
	if gameProcessedEvent then
		return
	end

	local keyCode = input.KeyCode
	if keyCode == Enum.KeyCode.F then
		local isSummoned = localCarState ~= nil and localCarState.IsSummoned
		if isSummoned then
			WatchController.SendCommand("RecallCar")
		else
			WatchController.SendCommand("SummonCar")
		end
	elseif keyCode == Enum.KeyCode.LeftShift then
		WatchController.SendCommand("ActivateBoost")
	elseif keyCode == Enum.KeyCode.E then
		WatchController.SendCommand("ToggleShield")
	elseif keyCode == Enum.KeyCode.Q then
		WatchController.SendCommand("FireWeapon")
	end
end

function WatchController.Init()
	if initialized then
		return
	end
	initialized = true

	local cmdEvent = Remotes.GetEvent(Remotes.RemoteNames.WatchCommand)
	local stateEvent = Remotes.GetEvent(Remotes.RemoteNames.CarStateUpdate)
	watchCommandEvent = cmdEvent
	carStateEvent = stateEvent

	stateEvent.OnClientEvent:Connect(function(newState: Types.CarRuntimeState)
		localCarState = newState
	end)

	UserInputService.InputBegan:Connect(onInputBegan)
end

return WatchController
