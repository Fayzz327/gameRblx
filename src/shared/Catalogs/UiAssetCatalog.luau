--!strict

--[[
	UiAssetCatalog.luau
	Typed registry for ForgeGUI-generated Roblox 2D GUI frames, panels, and buttons.
	After importing the transparent PNG files in assets/gui/ via Roblox Studio
	Asset Manager (Bulk Import), fill in each RobloxAssetId ("rbxassetid://...")
	so WatchHUD and GachaModal automatically apply the high-res GUI art.
]]

export type UiAssetEntry = {
	Id: string,
	Category: "HUD" | "Panel" | "Button",
	DisplayName: string,
	LocalFile: string,
	RobloxAssetId: string,
	AspectRatio: number?,
	Description: string,
}

local UiAssetCatalog = {}

local entries: { [string]: UiAssetEntry } = {
	WatchHudFrame = table.freeze({
		Id = "WatchHudFrame",
		Category = "HUD",
		DisplayName = "Watch Car Tactical Circular HUD Frame",
		LocalFile = "assets/gui/watch_hud_frame.png",
		RobloxAssetId = "",
		AspectRatio = 1.0,
		Description = "Bingkai jam tangan taktis bulat di pojok kiri atas (HP, Ultimate, Radar/Lock-on, Damage 4 part).",
	}),
	SkillSlotFrame = table.freeze({
		Id = "SkillSlotFrame",
		Category = "HUD",
		DisplayName = "Skill & Ultimate Hotbar Slot Frame",
		LocalFile = "assets/gui/skill_slot_frame.png",
		RobloxAssetId = "",
		AspectRatio = 1.0,
		Description = "Bingkai slot oktagon titanium-cyan-emas untuk hotbar skill (Q/E/R/F) & dodge.",
	}),
	GachaPanelFrame = table.freeze({
		Id = "GachaPanelFrame",
		Category = "Panel",
		DisplayName = "Garage & Gacha Spin Modal Panel",
		LocalFile = "assets/gui/gacha_panel_frame.png",
		RobloxAssetId = "",
		AspectRatio = 1388 / 815,
		Description = "Panel jendela futuristik untuk menu Slot Elemen, Normal Spin, Lucky Spin, & Garasi Part.",
	}),
	ActionButtonCyan = table.freeze({
		Id = "ActionButtonCyan",
		Category = "Button",
		DisplayName = "Primary Sci-Fi Action Button (Cyan)",
		LocalFile = "assets/gui/action_button_cyan.png",
		RobloxAssetId = "",
		AspectRatio = 1463 / 444,
		Description = "Tombol aksi utama (Normal Spin, Equip Part, Play Casual/FFA).",
	}),
	ActionButtonGold = table.freeze({
		Id = "ActionButtonGold",
		Category = "Button",
		DisplayName = "Premium Lucky Spin / Ranked Button (Gold)",
		LocalFile = "assets/gui/action_button_gold.png",
		RobloxAssetId = "",
		AspectRatio = 1571 / 500,
		Description = "Tombol aksi premium ber-mahkota jam (Lucky Spin, Ranked Match, Ultimate / Evolve).",
	}),
}

function UiAssetCatalog.Get(id: string): UiAssetEntry?
	return entries[id]
end

function UiAssetCatalog.GetAll(): { [string]: UiAssetEntry }
	return entries
end

function UiAssetCatalog.HasUploadedAsset(id: string): boolean
	local item = entries[id]
	return item ~= nil and item.RobloxAssetId ~= ""
end

return table.freeze(UiAssetCatalog)
