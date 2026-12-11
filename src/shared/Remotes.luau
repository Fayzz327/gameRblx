--!strict

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local FOLDER_NAME = "Remotes"

local RemoteNames = table.freeze({
	WatchCommand = "WatchCommand",
	CarStateUpdate = "CarStateUpdate",
	CombatEvent = "CombatEvent",
	MatchStateUpdate = "MatchStateUpdate",
})

local Remotes = {}
Remotes.RemoteNames = RemoteNames

local function ensureEventOnServer(folder: Folder, name: string): RemoteEvent
	local existing = folder:FindFirstChild(name)
	if existing and existing:IsA("RemoteEvent") then
		return existing
	end

	local remoteEvent = Instance.new("RemoteEvent")
	remoteEvent.Name = name
	remoteEvent.Parent = folder
	return remoteEvent
end

function Remotes.GetFolder(): Folder
	if RunService:IsServer() then
		local existing = ReplicatedStorage:FindFirstChild(FOLDER_NAME)
		local folder: Folder
		if existing and existing:IsA("Folder") then
			folder = existing
		else
			folder = Instance.new("Folder")
			folder.Name = FOLDER_NAME
			folder.Parent = ReplicatedStorage
		end

		for _, remoteName in pairs(RemoteNames) do
			ensureEventOnServer(folder, remoteName)
		end

		return folder
	end

	return ReplicatedStorage:WaitForChild(FOLDER_NAME) :: Folder
end

function Remotes.GetEvent(name: string): RemoteEvent
	local folder = Remotes.GetFolder()
	if RunService:IsServer() then
		return ensureEventOnServer(folder, name)
	end

	return folder:WaitForChild(name) :: RemoteEvent
end

return Remotes
