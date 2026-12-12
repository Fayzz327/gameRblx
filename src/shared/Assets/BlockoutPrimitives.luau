--!strict

export type PartSpec = {
	Name: string?,
	Size: Vector3,
	CFrame: CFrame?,
	Color: Color3,
	Material: Enum.Material?,
	Shape: Enum.PartType?,
	Transparency: number?,
	Reflectance: number?,
	CanCollide: boolean?,
	Massless: boolean?,
	Anchored: boolean?,
	Parent: Instance?,
}

export type WedgeSpec = {
	Name: string?,
	Size: Vector3,
	CFrame: CFrame?,
	Color: Color3,
	Material: Enum.Material?,
	Transparency: number?,
	Reflectance: number?,
	CanCollide: boolean?,
	Massless: boolean?,
	Anchored: boolean?,
	Parent: Instance?,
}

local BlockoutPrimitives = {}

function BlockoutPrimitives.CreatePart(spec: PartSpec): Part
	local part = Instance.new("Part")
	part.Name = spec.Name or "Block"
	part.Size = spec.Size
	part.Color = spec.Color
	part.Material = spec.Material or Enum.Material.SmoothPlastic
	part.Shape = spec.Shape or Enum.PartType.Block
	part.Transparency = spec.Transparency or 0
	part.Reflectance = spec.Reflectance or 0
	part.CanCollide = if spec.CanCollide ~= nil then spec.CanCollide else false
	part.Massless = if spec.Massless ~= nil then spec.Massless else true
	part.Anchored = if spec.Anchored ~= nil then spec.Anchored else false
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth

	if spec.CFrame then
		part.CFrame = spec.CFrame
	end
	if spec.Parent then
		part.Parent = spec.Parent
	end

	return part
end

function BlockoutPrimitives.CreateWedge(spec: WedgeSpec): WedgePart
	local wedge = Instance.new("WedgePart")
	wedge.Name = spec.Name or "Wedge"
	wedge.Size = spec.Size
	wedge.Color = spec.Color
	wedge.Material = spec.Material or Enum.Material.SmoothPlastic
	wedge.Transparency = spec.Transparency or 0
	wedge.Reflectance = spec.Reflectance or 0
	wedge.CanCollide = if spec.CanCollide ~= nil then spec.CanCollide else false
	wedge.Massless = if spec.Massless ~= nil then spec.Massless else true
	wedge.Anchored = if spec.Anchored ~= nil then spec.Anchored else false
	wedge.TopSurface = Enum.SurfaceType.Smooth
	wedge.BottomSurface = Enum.SurfaceType.Smooth

	if spec.CFrame then
		wedge.CFrame = spec.CFrame
	end
	if spec.Parent then
		wedge.Parent = spec.Parent
	end

	return wedge
end

function BlockoutPrimitives.CreateMountRoot(parent: Instance, name: string?): Part
	return BlockoutPrimitives.CreatePart({
		Name = name or "MountPoint",
		Size = Vector3.new(0.25, 0.25, 0.25),
		CFrame = CFrame.new(),
		Color = Color3.fromRGB(255, 255, 255),
		Transparency = 1,
		CanCollide = false,
		Massless = true,
		Anchored = false,
		Parent = parent,
	})
end

function BlockoutPrimitives.CreateSocket(parent: BasePart, name: string, localCFrame: CFrame): Attachment
	local attachment = Instance.new("Attachment")
	attachment.Name = name
	attachment.CFrame = localCFrame
	attachment.Parent = parent
	return attachment
end

function BlockoutPrimitives.WeldTo(part: BasePart, root: BasePart): WeldConstraint
	local weld = Instance.new("WeldConstraint")
	weld.Name = "BlockoutWeld"
	weld.Part0 = root
	weld.Part1 = part
	weld.Parent = part
	return weld
end

function BlockoutPrimitives.WeldDescendantsTo(container: Instance, root: BasePart)
	for _, descendant in ipairs(container:GetDescendants()) do
		if descendant:IsA("BasePart") and descendant ~= root then
			BlockoutPrimitives.WeldTo(descendant, root)
		end
	end
end

function BlockoutPrimitives.SetAnchored(container: Instance, anchored: boolean)
	for _, descendant in ipairs(container:GetDescendants()) do
		if descendant:IsA("BasePart") then
			descendant.Anchored = anchored
		end
	end
end

function BlockoutPrimitives.CreateLabel(
	adornee: BasePart,
	title: string,
	subtitle: string,
	accentColor: Color3,
	studsOffset: Vector3?
): BillboardGui
	local billboard = Instance.new("BillboardGui")
	billboard.Name = "BlockoutLabel"
	billboard.Adornee = adornee
	billboard.Size = UDim2.fromOffset(180, 52)
	billboard.StudsOffset = studsOffset or Vector3.new(0, 3.6, 0)
	billboard.MaxDistance = 95
	billboard.AlwaysOnTop = false
	billboard.Parent = adornee

	local frame = Instance.new("Frame")
	frame.Size = UDim2.fromScale(1, 1)
	frame.BackgroundColor3 = Color3.fromRGB(15, 23, 42)
	frame.BackgroundTransparency = 0.22
	frame.BorderSizePixel = 0
	frame.Parent = billboard

	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 8)
	corner.Parent = frame

	local stroke = Instance.new("UIStroke")
	stroke.Color = accentColor
	stroke.Thickness = 2
	stroke.Parent = frame

	local titleLabel = Instance.new("TextLabel")
	titleLabel.Size = UDim2.new(1, -10, 0, 24)
	titleLabel.Position = UDim2.fromOffset(5, 3)
	titleLabel.BackgroundTransparency = 1
	titleLabel.Text = title
	titleLabel.TextColor3 = Color3.fromRGB(248, 250, 252)
	titleLabel.Font = Enum.Font.GothamBold
	titleLabel.TextSize = 14
	titleLabel.TextTruncate = Enum.TextTruncate.AtEnd
	titleLabel.Parent = frame

	local subLabel = Instance.new("TextLabel")
	subLabel.Size = UDim2.new(1, -10, 0, 20)
	subLabel.Position = UDim2.fromOffset(5, 27)
	subLabel.BackgroundTransparency = 1
	subLabel.Text = subtitle
	subLabel.TextColor3 = accentColor
	subLabel.Font = Enum.Font.GothamMedium
	subLabel.TextSize = 12
	subLabel.TextTruncate = Enum.TextTruncate.AtEnd
	subLabel.Parent = frame

	return billboard
end

return BlockoutPrimitives
