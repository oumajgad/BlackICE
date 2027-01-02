#define BRIGHTNESS 0.05 //-0.03
#define CONTRAST 1.0
#define DESATURATION 0.3

#define X_OFFSET 0.5
#define Z_OFFSET 0.5

#define X_MAGIC 0.5f
#define Y_MAGIC 0.5f

#define X_TILE_STRETCH_FACTOR 4.0f
#define Y_TILE_STRETCH_FACTOR 4.0f

#define LIGHTNESS 1.0

#define LAND_ALT 0.35
#define SEA_FLOOR_ALT 0.0

texture tex0 < string ResourceName = "Base.tga"; >;		// Base texture
texture tex1 < string ResourceName = "Terrain.tga"; >;	// Terrain texture
texture tex2 < string ResourceName = "Color.dds"; >;		// Color texture
texture tex3 < string ResourceName = "Alpha.dds"; >;		// Terrain Alpha Mask
texture tex4 < string ResourceName = "BorderDirection.dds"; >;	// Borders texture
texture tex5 < string ResourceName = "test_noise.dds"; >;
texture tex6 < string ResourceName = "CountryBorders.dds"; >;
texture tex7 < string ResourceName = "TerraIncog.dds"; >;


float4x4 WorldMatrix		: World;
float4x4 ViewMatrix		: View;
float4x4 ProjectionMatrix	: Projection;
float4x4 AbsoluteWorldMatrix;
float3	 LightDirection;
float	 vAlpha;

float	ColorMapHeight;
float	ColorMapWidth;

float	ColorMapTextureHeight;
float	ColorMapTextureWidth;

float	MapWidth;
float	MapHeight;

float	BorderWidth;
float	BorderHeight;

const float3 GREYIFY = float3( 0.212671, 0.715160, 0.072169 );

sampler BaseTexture  =
sampler_state
{
    Texture = <tex0>;
    MinFilter = Linear; //Point;
    MagFilter = Linear; //Point;
    MipFilter = Linear; //None;
    AddressU = Wrap;
    AddressV = Wrap;
};

sampler TreeTexture  =
sampler_state
{
    Texture = <tex0>;
    MinFilter = Linear; //Point;
    MagFilter = Linear; //Point;
    MipFilter = None;
    AddressU = Wrap;
    AddressV = Wrap;
};


sampler MapTexture  =
sampler_state
{
    Texture = <tex1>;
    MinFilter = Linear; //Point;
    MagFilter = Linear; //Point;
    MipFilter = Linear; //None;
    AddressU = Wrap;
    AddressV = Wrap;
};

sampler NoiseTexture  =
sampler_state
{
    Texture = <tex5>;
    MinFilter = Linear; //Point;
    MagFilter = Linear; //Point;
    MipFilter = Linear; //None;
    AddressU = Wrap;
    AddressV = Wrap;
};

sampler OverlayTexture  =
sampler_state
{
    Texture = <tex5>;
    MinFilter = Linear; //Point;
    MagFilter = Linear; //Point;
    MipFilter = Linear; //None;
    AddressU = Wrap;
    AddressV = Wrap;
};

sampler StripesTexture  =
sampler_state
{
    Texture = <tex7>;
    MinFilter = Linear; //Point;
    MagFilter = Linear; //Point;
    MipFilter = Linear;
    AddressU = Wrap;
    AddressV = Wrap;
};


sampler ColorTexture  =
sampler_state
{
    Texture = <tex4>;
    MinFilter = Linear;
    MagFilter = Linear;
    MipFilter = None;
    AddressU = Wrap;
    AddressV = Wrap;
};

// used for political, religious etc etc..
sampler GeneralTexture  =
sampler_state
{
    Texture = <tex2>;
    MinFilter = Point;
    MagFilter = Point;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;
};

sampler GeneralTexture2  =
sampler_state
{
    Texture = <tex3>;
    MinFilter = Point;
    MagFilter = Point;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;
};


sampler TerrainAlphaTexture  =
sampler_state
{
    Texture = <tex3>;
    MinFilter = Point;
    MagFilter = Point;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;
};

sampler TextureSheet  =
sampler_state
{
    Texture = <tex6>;
    MinFilter = Linear;
    MagFilter = Linear;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;
};

sampler BorderDirectionTexture  =
sampler_state
{
    Texture = <tex4>;
    MinFilter = Linear;
    MagFilter = Point;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;
};

sampler WinterTexture  =
sampler_state
{
    Texture = <tex2>;
    MinFilter = Point;
    MagFilter = Point;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;
};

sampler BorderTexture  =
sampler_state
{
    Texture = <tex2>;
    MinFilter = Linear;
    MagFilter = Linear;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;



};

sampler ProvinceBorderTexture  =
sampler_state
{
    Texture = <tex5>;
    MinFilter = Point; //Linear;
    MagFilter = Point; //Linear;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;
};

sampler CountryBorderTexture  =
sampler_state
{
    Texture = <tex6>;
    MinFilter = Point; //Linear;
    MagFilter = Point; //Linear;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;
};

sampler BorderDiagTexture  =
sampler_state
{
    Texture = <tex1>;
    MinFilter = Point; //Linear;
    MagFilter = Point; //Linear;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;
};

sampler QuadIndexTexture  =
sampler_state
{
    Texture = <tex1>;
    MinFilter = Point; //Linear;
    MagFilter = Point; //Linear;
    MipFilter = None;
    AddressU = Mirror;
    AddressV = Mirror;
};

sampler TerraIncognitaTextureTerrain =
sampler_state
{
    Texture = <tex7>;
    MinFilter = Linear;
    MagFilter = Linear;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;
};

sampler TerraIncognitaTextureTree =
sampler_state
{
    Texture = <tex1>;
    MinFilter = Linear;
    MagFilter = Linear;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;
};


struct VS_INPUT
{
    int2 vPosition  : POSITION;
    int2 vProvinceId : TEXCOORD0;
};

struct VS_BORDER_INPUT
{
	int4 vPositionBorderLookup : POSITION;
	float4 vBorderOffsetColor : COLOR0;
};

struct VS_INPUT_BEACH
{
    float2 vPosition  : POSITION;
    float4 vTerrainIndexColor : COLOR0;
};

struct VS_MAP_OUTPUT
{
    float4  vPosition : POSITION;
    float3  vTexCoord0 : TEXCOORD0;	// third beein' lightIntensity
    float2  vTexCoord1 : TEXCOORD1;
    float2  vColorTexCoord : TEXCOORD2;
	float2	vProvinceId : TEXCOORD3;
    float2  vTerrainTexCoord : TEXCOORD4;
    float4	vTerrainIndexColor : TEXCOORD5;
};

struct VS_OUTPUT_BEACH
{
    float4  vPosition : POSITION;
    float2  vTexCoordBase : TEXCOORD0;
    float2  vColorTexCoord : TEXCOORD1;
	// Later put this into ONE texcoord, this is easier for debugging etc..
    float3  vLightIntensity : TEXCOORD2;
    float2 vProvinceIndexCoord  : TEXCOORD3;
    float2 vBorderTexCoord0		: TEXCOORD4;

    float4 vTerrainIndexColor : TEXCOORD5;
    float2  vTexCoord1 : TEXCOORD6;
    float4 vBorderOffsetColor : COLOR0;
};

struct VS_INPUT_PTI
{
    float2 vPosition  : POSITION;
};

struct VS_OUTPUT_PTI
{
    float4  vPosition : POSITION;
};


struct VS_INPUT_TREE
{
    float3 vPosition : POSITION;
    float2 vTexCoord : TEXCOORD0;
};

struct VS_OUTPUT_TREE
{
    float4 vPosition   : POSITION;
    float2 vTexCoord   : TEXCOORD0;
    float2 vTexCoordTI : TEXCOORD1;
};

///////	//////////////////////////////////////////////////////////////////////////


half rn(float xx){

	half x0=floor(xx);
	half x1=x0+1;
	half v0 = frac(sin (x0*.014686)*31718.927+x0);
	half v1 = frac(sin (x1*.014686)*31718.927+x1);

	return (v0*(1-frac(xx))+v1*(frac(xx)))*2-1*sin(xx);
}

float TerrainIndexOffsetX;
float TerrainIndexOffsetY;

float TerrainIndexSizeX;
float TerrainIndexSizeY;

#define TILE_STRETCH_FACTOR 8.0
#define TILE_STRETCH_DIVIDE 0.125 //1.0 / TILE_STRETCH_FACTOR

//Change these when changing num tiles....
const float NUM_TILES_X = 1.0/16.0;
const float NUM_TILES_Y = 1.0/16.0;

#define NUM_TERRAINS_FACTOR 16.0 //NUM_TILES_X * 256.0 / Num Terrains?
#define X_CLAMP 0.0622
#define Y_CLAMP 0.0622
//...

struct TILE_STRUCT
{
    float2  vTexCoord0 : TEXCOORD0;
    float2  vTexCoord1 : TEXCOORD1;
    float2  vColorTexCoord : TEXCOORD2;
    float4 vTerrainIndexColor : COLOR0;
};


float4 GenerateTiles( TILE_STRUCT v )
{
	float4 IndexColor = tex2D( QuadIndexTexture, v.vTerrainIndexColor.xy ); //Coordinates for for quad texture of index colors
	float4 ColorColor = tex2D( ColorTexture, v.vTexCoord1 ); //Coordinates for colormap

	float2 noisecoord = v.vTexCoord0+0.5;
	float3 noisy = tex2D(NoiseTexture, noisecoord ).rgb;

	IndexColor *= 256.0; //size of colorbyte

	float4 IndexCoordX = fmod(IndexColor, NUM_TERRAINS_FACTOR); //x coord in tiles sheet
	IndexCoordX = trunc(IndexCoordX);
	float4 vIndexCoordX = IndexCoordX / NUM_TERRAINS_FACTOR;

	float4 IndexCoordY = IndexColor / NUM_TERRAINS_FACTOR; //y coord in tiles sheet
	IndexCoordY = trunc(IndexCoordY);
	float4 vIndexCoordY = IndexCoordY * NUM_TILES_Y;

	float2 TexCoord = v.vColorTexCoord + 0.5;
	TexCoord = frac( TexCoord ); // 0 => 1 range.. only thing we need is the decimal part.
	TexCoord.x = 1.0 - TexCoord.x;

	float2 PixelTexCoord = v.vTexCoord0 + 0.5;
	PixelTexCoord = frac( PixelTexCoord ); // 0 => 1 range.. only thing we need is the decimal part.

	TexCoord.x *= NUM_TILES_X;
	TexCoord.y *= NUM_TILES_Y;

	TexCoord.x = clamp( TexCoord.x, 0.001, X_CLAMP );
	TexCoord.y = clamp( TexCoord.y, 0.001, Y_CLAMP );

	float2 uvThis;
	uvThis.x = vIndexCoordX.x;
	uvThis.y = vIndexCoordY.x;

	float4 LeftTerrain = tex2D( TextureSheet, TexCoord + uvThis );

	uvThis.x = vIndexCoordX.y;
	uvThis.y = vIndexCoordY.y;

	float4 UpLeftTerrain = tex2D( TextureSheet, TexCoord + uvThis );

	uvThis.x = vIndexCoordX.z;
	uvThis.y = vIndexCoordY.z;

	float4 Terrain = tex2D( TextureSheet, TexCoord + uvThis ); //->left

	//return Terrain;
	uvThis.x = vIndexCoordX.w;
	uvThis.y = vIndexCoordY.w;

	float4 UpTerrain = tex2D( TextureSheet, TexCoord + uvThis ); //->upleft



	//noisy.x = tex2D(NoiseTexture, noisecoord / 12 ).r;
	//noisy.y = tex2D(NoiseTexture, noisecoord / 2 + 1.5 ).r;
	//noisy.z = tex2D(NoiseTexture, noisecoord / 6 + 2.0 ).r;

	//noisy -= 0.5;
	//noisy *= 0.5;

	//float2 noiseVector = { 0.1f, 0.9f };
	//float3 NoiseOffset = noise( noiseVector );

	// Soften the edges by applying a noise offset -Marneman
	float3 NoiseOffset = rn(0.5);
	noisy -= NoiseOffset;
	noisy *= NoiseOffset;

	float4 x1 = lerp( LeftTerrain, Terrain, saturate( PixelTexCoord.x +  + noisy.x)  );
	float4 x2 = lerp( UpLeftTerrain, UpTerrain, saturate( PixelTexCoord.x  + noisy.y ) );

	// Adjust saturation/brightness a bit -Marneman
	x1 = 1.30 * x1;
	x2 = 1.30 * x2;

	float4 y1 = lerp( x1,x2, saturate( PixelTexCoord.y + noisy.z )  );

	// The 0.50 below is for adjusting brightness -Marneman
	y1 = 0.50 * (y1 + ColorColor);

	return y1;
}

const float vXStretch = 16; //higher gives textures more stretch change both values
const float vYStretch = 16;

///////////////////////////////////////////////////////////////////////////////////////
// Map vertex shaders
///////////////////////////////////////////////////////////////////////////////////////
#define PROVINCE_LOOKUP_SIZE 256.0f
VS_MAP_OUTPUT VertexShader_Map_General(const VS_INPUT v )
{
	VS_MAP_OUTPUT Out = (VS_MAP_OUTPUT)0;

	float4 vPosition = float4( v.vPosition.x + 0.5f, LAND_ALT, v.vPosition.y + 0.5f, 1 );
	//float4 vPosition = float4( v.vPosition.x, LAND_ALT, v.vPosition.y, 1 );

	float4x4 WorldView = mul(WorldMatrix, ViewMatrix);
	float3 P = mul(vPosition, (float4x3)WorldView);
	Out.vPosition  = mul(float4(P, 1), ProjectionMatrix);


	float4 WorldPosition = mul( vPosition, AbsoluteWorldMatrix );

	///////New Stuff

	float WorldX = WorldPosition.x;
	float WorldY = WorldPosition.z;

	Out.vColorTexCoord.xy = float2( WorldX/X_TILE_STRETCH_FACTOR, WorldY/Y_TILE_STRETCH_FACTOR );
	//Out.vColorTexCoord.xy = float2( WorldX/8.0, WorldY/8.0 );

	Out.vTexCoord0.xy = float2( WorldX, WorldY );
	//Out.vColorTexCoord.xy = float2( WorldX, WorldY );

	WorldX = (ColorMapWidth * WorldPosition.x) / MapWidth;
	WorldY = (ColorMapHeight * WorldPosition.z) / MapHeight;
	Out.vTexCoord1.xy = float2( ( WorldX + X_OFFSET)/ColorMapTextureWidth, (WorldY + Z_OFFSET)/ColorMapTextureHeight );


	Out.vTerrainIndexColor.x = ((WorldPosition.x - TerrainIndexOffsetX) + X_MAGIC) / TerrainIndexSizeX;
	Out.vTerrainIndexColor.y = ((WorldPosition.z - TerrainIndexOffsetY) + Y_MAGIC) / TerrainIndexSizeY;

	Out.vTerrainIndexColor = clamp(Out.vTerrainIndexColor,0.0,1.0);

	//// End new stuff


	float2 TerrainCoord = WorldPosition.xz;
	TerrainCoord += 0.5;
	TerrainCoord /= 8.0;
	Out.vTerrainTexCoord  = TerrainCoord;

	Out.vProvinceId = v.vProvinceId;

	return Out;
}

VS_MAP_OUTPUT VertexShader_Map_General_Low(const VS_INPUT v )
{
	VS_MAP_OUTPUT Out = (VS_MAP_OUTPUT)0;

	float4 vPosition = float4( v.vPosition.x + 0.5f, LAND_ALT, v.vPosition.y + 0.5f, 1 );

	float4x4 WorldView = mul(WorldMatrix, ViewMatrix);
	float3 P = mul(vPosition, (float4x3)WorldView);
	Out.vPosition  = mul(float4(P, 1), ProjectionMatrix);

	//float3 VertexNormal = mul( v.vNormal, WorldMatrix );
	//float3 direction = normalize( LightDirection );
	//Out.vTexCoord0.xy = v.vTexCoord;
	//Out.vTexCoord0.z = max( dot( VertexNormal, -direction ), 0.5f );
	//Out.vTexCoord1  = v.vTexCoord;
	//Out.vProvinceIndexCoord = v.vProvinceIndexCoord;

	float4 WorldPosition = mul( vPosition, AbsoluteWorldMatrix );

	///////New Stuff

	//Out.vBorderOffsetColor = v.vBorderOffsetColor;

	float WorldX = WorldPosition.x;
	float WorldY = WorldPosition.z;

	Out.vColorTexCoord.xy = float2( WorldX/512.0, WorldY/512.0 );
	Out.vTexCoord0.xy = float2( WorldX, WorldY );
	//Out.vColorTexCoord.xy = float2( WorldX, WorldY );

	WorldX = (ColorMapWidth * WorldPosition.x) / MapWidth;
	WorldY = (ColorMapHeight * WorldPosition.z) / MapHeight;
	Out.vTexCoord1.xy = float2( ( WorldX + X_OFFSET)/ColorMapTextureWidth, (WorldY + Z_OFFSET)/ColorMapTextureHeight );

	Out.vTerrainIndexColor.x = ((WorldPosition.x - TerrainIndexOffsetX) + X_MAGIC) / TerrainIndexSizeX;
	Out.vTerrainIndexColor.y = ((WorldPosition.z - TerrainIndexOffsetY) + Y_MAGIC) / TerrainIndexSizeY;

	Out.vTerrainIndexColor = clamp(Out.vTerrainIndexColor,0.0,1.0);

	//// End new stuff


	float2 TerrainCoord = WorldPosition.xz;
	TerrainCoord += 0.5;
	TerrainCoord /= 8.0;
	Out.vTerrainTexCoord  = TerrainCoord;

	Out.vProvinceId = v.vProvinceId;

	return Out;
}

VS_MAP_OUTPUT VertexShader_Map(const VS_INPUT v )
{
	VS_MAP_OUTPUT Out = (VS_MAP_OUTPUT)0;

	float4 vPosition = float4( v.vPosition.x + X_MAGIC, LAND_ALT, v.vPosition.y +Y_MAGIC, 1 );
	//float4 vPosition = float4( v.vPosition.x, LAND_ALT, v.vPosition.y, 1 );

	float4x4 WorldView = mul(WorldMatrix, ViewMatrix);
	float3 P = mul(vPosition, (float4x3)WorldView);
	Out.vPosition  = mul(float4(P, 1), ProjectionMatrix);

	Out.vProvinceId = v.vProvinceId;

	float4 WorldPosition = mul( vPosition, AbsoluteWorldMatrix );

	float WorldX = WorldPosition.x;
	float WorldY = WorldPosition.z;

	Out.vColorTexCoord.xy = float2( WorldX/X_TILE_STRETCH_FACTOR, WorldY/Y_TILE_STRETCH_FACTOR );
	Out.vTexCoord0.xy = float2( WorldX, WorldY );

	WorldX = (ColorMapWidth * WorldPosition.x) / MapWidth;
	WorldY = (ColorMapHeight * WorldPosition.z) / MapHeight;
	Out.vTexCoord1.xy = float2( ( WorldX + X_OFFSET)/ColorMapTextureWidth, (WorldY + Z_OFFSET)/ColorMapTextureHeight );

	Out.vTerrainIndexColor.x = ((WorldPosition.x - TerrainIndexOffsetX) + X_MAGIC) / TerrainIndexSizeX;
	Out.vTerrainIndexColor.y = ((WorldPosition.z - TerrainIndexOffsetY) + Y_MAGIC) / TerrainIndexSizeY;

	Out.vTerrainIndexColor = clamp(Out.vTerrainIndexColor,0.0,1.0);
	return Out;
}

///////////////////////////////////////////////////////////////////////////////////////
// Map fragment shaders
///////////////////////////////////////////////////////////////////////////////////////

#define COLOR_VALUE 0.9
#define COLOR_LIGHTNESS 1.5

float4 White = float4( 1, 1, 1, 1 );

#ifdef OPENHOI3_MAP_COLOURS
// BlackICE's own map colours, drawn by OpenHOI3 alone and only while its "Legacy map" is off. The ground is
// the terrain's own picture, muted and lit; each country's colour is laid over it as a tint, light within the country
// and strongest along its border, as the lines after each #else mix the colour into a grey ground at three tenths
// throughout. "known" is the palette's alpha, which OpenHOI3 fills with what the player knows of the province - 1
// known, 0.5 little - in place of halving the colour: a province known little of is tinted by a muted, darker ghost of
// its colour. Land nobody owns has 0.6, and is grey either way.
// The figures a map look may give otherwise, a theme's (OpenHOI3's effect_figures, interface/openhoi/maplook.txt)
float OpenhoiInner = 0.55;
float OpenhoiInnerClose = 0.46;
float OpenhoiTintFloor = 0.55;
float OpenhoiTintGain = 0.9;
float OpenhoiLight = 1.05;
float OpenhoiTintSaturation = 1.0;
float OpenhoiGroundSaturation = 0.9;
float OpenhoiGroundLight = 1.0;
float OpenhoiRimDark = 0.6;
float OpenhoiRim = 0.95;
float OpenhoiBandDark = 0.42;
float OpenhoiGhostGrey = 0.18;
float OpenhoiGhostDark = 0.84;
float3 OpenhoiFogColour = float3( 0.50, 0.53, 0.58 );
float OpenhoiFogAmount = 0.16;
float3 OpenhoiNightTone = float3( 0.64, 0.68, 0.80 );
float3 OpenhoiLightsColour = float3( 1.0, 0.74, 0.40 );
float OpenhoiLightsStrength = 0.75;
float OpenhoiReliefContrast = 0.6;
float OpenhoiReliefLow = 0.82;
float OpenhoiReliefHigh = 1.12;
float3 OpenhoiSelectionColour = float3( 1.0, 0.86, 0.55 );
float3 OpenhoiFrontColour = float3( 1.0, 0.32, 0.12 );
float OpenhoiFrontStrength = 0.3;
float OpenhoiProvinceDark = 0.8;
float OpenhoiStripeEvery = 5.0;	// occupied land's stripes: how far apart, in map pixels, and how much of it they are
float OpenhoiStripeShare = 0.38;
float3 OpenhoiGroundTone = float3( 1.0, 1.0, 1.0 );
// The political map as the original draws it, over the ground's own pictures in their own light, with its red lines between two countries: how much of that, for a look
// that wants the old map. Nought: the look above.
float OpenhoiOriginal = 0.0;
float3 OpenhoiOriginalLine = float3( 0.74, 0.12, 0.10 );
float OpenhoiOriginalDashes = 0.0;	// 1: the original's own red dashes out of borders.tga and borders2.tga between two countries, in place of that line
// The factions' map (the political mode's own list) gives the land of no faction this paper. The original's formula, which knows no such map, would make of it the grey the Axis
// has in the legend, so that land is drawn as the paper it is.
float3 OpenhoiOriginalPaper = float3( 0.9255, 0.9098, 0.8706 );
float OpenhoiLamplight = 0.0;
float3 OpenhoiLamp = float3( 1.0, 1.0, 1.0 );
float3 OpenhoiDusk = float3( 1.0, 1.0, 1.0 );
float OpenhoiDuskGrey = 0.0;
float OpenhoiLampKnee = 0.0;
// A situation board (nought: none): every country's edge an engraved line with light in it, which runs a little way into the land; the
// provinces' borders thin lines. How strong; the light's own colour, and how much of the country's is in it;
// how far it runs in, in screen pixels; how plain the provinces' lines are.
float OpenhoiBoard = 0.0;
float3 OpenhoiBoardLight = float3( 0.79, 0.95, 0.86 );
float OpenhoiBoardOwn = 0.6;
float OpenhoiBoardReach = 10.0;
float OpenhoiBoardCut = 0.24;	// how wide the line itself is near the ground, in map pixels
float OpenhoiBoardProvinces = 0.10;
float OpenhoiBoardFront = 0.0;	// a front as a drawn line with light in it, in place of the glow along it: how strong
// And the terrain's own view as a photograph taken from very high up (nought: none): how far it is toned to one colour, that colour in its darks and its lights,
// and how much of the light it keeps.
float OpenhoiBoardPhoto = 0.0;
float3 OpenhoiBoardPhotoDark = float3( 0.03, 0.07, 0.09 );
float3 OpenhoiBoardPhotoLight = float3( 0.80, 0.92, 0.90 );
float OpenhoiBoardPhotoGain = 0.8;
// The map printed (the share of it; 0 none): its hills one flat tone cut into the land and not shaded, its night sprayed on, its fronts a solid band with a cut edge, a little grain of the paper, and the folds of a wall map.
float OpenhoiFlat = 0.0;
float OpenhoiFlatHill = 0.90;
float OpenhoiFlatFrom = 0.975;
float OpenhoiFlatGrain = 0.035;
float OpenhoiFold = 0.0;
float2 OpenhoiFoldEvery = float2( 468.0, 360.0 );
// The terrain map mode printed (the share of it; 0 none): its ground brought to three inks - what is dark of it, woods and
// towns, the middle, and the open land - with so much of its own colour kept, and the land not known a little under a shade.
float OpenhoiPrint = 0.0;
float3 OpenhoiPrintDark = float3( 0.35, 0.40, 0.33 );
float3 OpenhoiPrintMiddle = float3( 0.62, 0.62, 0.48 );
float3 OpenhoiPrintLight = float3( 0.86, 0.81, 0.66 );
float OpenhoiPrintLow = 0.17;
float OpenhoiPrintHigh = 0.42;
float OpenhoiPrintOwn = 0.25;
float OpenhoiPrintUnseen = 0.80;

// The map's distance fields, which OpenHOI3 gives a land effect by this name: in each pixel how far it is from the
// nearest border between two colours of the map (red), between two provinces (green) and from the coast (blue), and
// a class of its colour and of its province (alpha) - read pixel by pixel, and measured smoothly between them here.
texture OpenhoiBorderField < string ResourceName = "Base.tga"; >;
// 1 while the fields' borders are those of the colours drawn, 0 while OpenHOI3 is making them again for a mode just shown
float OpenhoiFieldsFresh;
sampler OpenhoiField =
sampler_state
{
	Texture = <OpenhoiBorderField>;
	MinFilter = Point;
	MagFilter = Point;
	MipFilter = None;
	AddressU = Wrap;
	AddressV = Clamp;
};

float4 OpenhoiTexel( float2 cell )
{
	return tex2D( OpenhoiField, float2( ( cell.x + 0.5 ) / MapWidth, ( cell.y + 0.5 ) / MapHeight ) );
}

// A pixel's two classes, of its colour and of its province: nought at sea.
float2 OpenhoiClasses( float a )
{
	float n = floor( a * 255.0 + 0.5 );
	float c = floor( n / 16.0 );
	return float2( c, n - c * 16.0 );
}

// A pixel's distance made negative where it lies across a border from the point's own side.
float OpenhoiSide( float d, float cls, float own )
{
	float across = step( 0.5, abs( cls - own ) ) * step( 0.5, cls ) * step( 0.5, own );
	return d * ( 1.0 - 2.0 * across );
}

float OpenhoiFar( float v )
{
	return v * v * 48.0;
}

// The coast's distance, more than nought on land and less at sea, smoothed by OpenHOI3 so that its steps run as curves.
float OpenhoiShore( float v )
{
	float s = v * 2.0 - 1.0;
	return sign( s ) * s * s * 48.0;
}

// How far a point of the map is, in map pixels, from the nearest border between two colours (x), between two
// provinces (y) and from the coast (z); w the last again, less than nought at sea - the coast run smoothly. The first two run smoothly between the map's pixels: each of the
// four nearest pixels' distances counted as across the border where it lies on the other side of it from the point.
float4 OpenhoiBorders( float2 world )
{
	float2 p = world - 0.5;
	float2 i = floor( p );
	float2 f = p - i;
	float4 t00 = OpenhoiTexel( i );
	float4 t10 = OpenhoiTexel( i + float2( 1, 0 ) );
	float4 t01 = OpenhoiTexel( i + float2( 0, 1 ) );
	float4 t11 = OpenhoiTexel( i + float2( 1, 1 ) );
	float2 c00 = OpenhoiClasses( t00.a );
	float2 c10 = OpenhoiClasses( t10.a );
	float2 c01 = OpenhoiClasses( t01.a );
	float2 c11 = OpenhoiClasses( t11.a );
	float2 own = lerp( lerp( c00, c10, step( 0.5, f.x ) ), lerp( c01, c11, step( 0.5, f.x ) ), step( 0.5, f.y ) );
	float country = lerp(
		lerp( OpenhoiSide( OpenhoiFar( t00.r ), c00.x, own.x ), OpenhoiSide( OpenhoiFar( t10.r ), c10.x, own.x ), f.x ),
		lerp( OpenhoiSide( OpenhoiFar( t01.r ), c01.x, own.x ), OpenhoiSide( OpenhoiFar( t11.r ), c11.x, own.x ), f.x ), f.y );
	float province = lerp(
		lerp( OpenhoiSide( t00.g * 7.96875, c00.y, own.y ), OpenhoiSide( t10.g * 7.96875, c10.y, own.y ), f.x ),
		lerp( OpenhoiSide( t01.g * 7.96875, c01.y, own.y ), OpenhoiSide( t11.g * 7.96875, c11.y, own.y ), f.x ), f.y );
	float coast = lerp( lerp( OpenhoiShore( t00.b ), OpenhoiShore( t10.b ), f.x ), lerp( OpenhoiShore( t01.b ), OpenhoiShore( t11.b ), f.x ), f.y );
	return float4( abs( country ), abs( province ), abs( coast ), coast );
}

// The land's relief, which OpenHOI3 gives a land effect by this name - a soft height made from the terrain's kinds,
// mountains highest - lit by the sun from the north-west, so the ranges stand out under the countries' colours.
texture OpenhoiRelief < string ResourceName = "Base.tga"; >;
sampler OpenhoiHeights =
sampler_state
{
	Texture = <OpenhoiRelief>;
	MinFilter = Linear;
	MagFilter = Linear;
	MipFilter = None;
	AddressU = Wrap;
	AddressV = Clamp;
};

float OpenhoiHeight( float2 world )
{
	return tex2D( OpenhoiHeights, float2( world.x / MapWidth, world.y / MapHeight ) ).r;
}

// How a point is lit by its slope: 1 on the flat, darker turned away from the sun, lighter towards it. The world's x is
// east and its y the map's rows, counting south.
float OpenhoiShade( float2 world )
{
	float e = 2.0;
	float dx = OpenhoiHeight( world + float2( e, 0.0 ) ) - OpenhoiHeight( world - float2( e, 0.0 ) );
	float dy = OpenhoiHeight( world + float2( 0.0, e ) ) - OpenhoiHeight( world - float2( 0.0, e ) );
	float3 n = normalize( float3( -dx * 2.6, 1.0, -dy * 2.6 ) );
	float3 sun = normalize( float3( -0.6, 0.8, -0.45 ) );
	float lit = clamp( 1.0 + ( dot( n, sun ) - sun.y ) * OpenhoiReliefContrast, OpenhoiReliefLow, OpenhoiReliefHigh );
	if ( OpenhoiFlat > 0.0 )
	{
		// the slope turned from the light in one darker tone, a grain of the one or of the other where they meet
		float cell = exp2( floor( log2( max( 0.5 * ( fwidth( world.x ) + fwidth( world.y ) ), 0.0001 ) ) + 0.5 ) );
		float2 at = floor( world / cell );
		float grain = frac( sin( dot( at, float2( 12.9898, 78.233 ) ) ) * 43758.5453 ) - 0.5;
		float2 fold = abs( frac( world / OpenhoiFoldEvery + 0.37 ) - 0.5 ) * OpenhoiFoldEvery;
		float folded = 1.0 - smoothstep( 0.4 * cell, 1.6 * cell, min( fold.x, fold.y ) );
		float hill = lerp( 1.0, OpenhoiFlatHill, step( lit + grain * 0.03, OpenhoiFlatFrom ) );
		lit = lerp( lit, hill * ( 1.0 + grain * OpenhoiFlatGrain ) * ( 1.0 - folded * OpenhoiFold ), OpenhoiFlat );
	}
	return lit;
}

// Day and night: OpenHOI3 hands the land effects where the sun is overhead and its declination (OpenhoiSun, degrees;
// its z 1 when the map has day and night) and where the map's longitudes and latitudes are (OpenhoiGlobe: Greenwich's
// column and the equator's row counted from the south as shares of the map, and a degree as shares across and up), and the land's lights
// (OpenhoiLights). The night side is darkened to a cold blue and its towns lit, with a soft twilight between.
float4 OpenhoiSun;
float4 OpenhoiGlobe;
texture OpenhoiLights < string ResourceName = "Base.tga"; >;
sampler OpenhoiLightsMap =
sampler_state
{
	Texture = <OpenhoiLights>;
	MinFilter = Linear;
	MagFilter = Linear;
	MipFilter = None;
	AddressU = Wrap;
	AddressV = Clamp;
};

float OpenhoiNightAt( float2 uv )
{
	float lon = ( uv.x - OpenhoiGlobe.x ) / OpenhoiGlobe.z;
	float lat = clamp( ( uv.y - OpenhoiGlobe.y ) / OpenhoiGlobe.w, -89.0, 89.0 );
	float h = ( lon - OpenhoiSun.x ) * 0.0174533;
	float phi = lat * 0.0174533;
	float d = OpenhoiSun.y * 0.0174533;
	float e = sin( phi ) * sin( d ) + cos( phi ) * cos( d ) * cos( h );
	return smoothstep( 0.10, -0.12, e ) * OpenhoiSun.z;
}

float3 OpenhoiNight( float3 colour, float2 world )
{
	float2 uv = float2( world.x / MapWidth, world.y / MapHeight );
	float night = OpenhoiNightAt( uv );
	if ( OpenhoiFlat > 0.0 )
	{
		float cell = exp2( floor( log2( max( 0.5 * ( fwidth( world.x ) + fwidth( world.y ) ), 0.0001 ) ) + 0.5 ) );
		float2 at = floor( world / cell );
		night = lerp( night, step( frac( sin( dot( at, float2( 39.346, 11.135 ) ) ) * 43758.5453 ), night ), OpenhoiFlat );
	}
	colour = lerp( colour, colour * float3( OpenhoiNightTone ), night );
	float lights = tex2D( OpenhoiLightsMap, uv ).r;
	return colour + float3( OpenhoiLightsColour ) * lights * night * OpenhoiLightsStrength;
}

// The fronts: how far each point is from a border between two provinces whose controllers are at war, which OpenHOI3
// gives a land effect by this name; along them the border takes a faint warm glow, slowly pulsing.
texture OpenhoiFronts < string ResourceName = "Base.tga"; >;
sampler OpenhoiFrontMap =
sampler_state
{
	Texture = <OpenhoiFronts>;
	MinFilter = Linear;
	MagFilter = Linear;
	MipFilter = None;
	AddressU = Wrap;
	AddressV = Clamp;
};

float3 OpenhoiFront( float3 colour, float2 world, float edge, float px )
{
	float v = tex2D( OpenhoiFrontMap, float2( world.x / MapWidth, world.y / MapHeight ) ).r;
	float d = v * v * 64.0;
	if ( OpenhoiBoardFront > 0.0 )
	{
		// a line drawn along the border itself, its light falling off within a few pixels
		float there = ( 1.0 - smoothstep( 1.6, 4.0, d ) ) * OpenhoiBoardFront;
		float wide = max( 1.5 * px, 0.20 );
		colour += float3( OpenhoiFrontColour ) * exp( -edge / max( 3.0 * px, 0.40 ) ) * 0.26 * there;
		return lerp( colour, float3( OpenhoiFrontColour ), ( 1.0 - smoothstep( wide - 0.5 * px, wide + 0.5 * px, edge ) ) * there );
	}
	float w = max( 4 * px, 0.9 );
	float3 before = colour;
	// a faint ember glow on the border as it is drawn, its band warmed a little: screened over the colour, so that it
	// lightens what is there rather than painting over it
	float glow = exp( -d * d / ( w * w ) );
	float pulse = 0.8 + 0.2 * sin( OpenhoiTime * 2.0 );
	colour = lerp( colour, colour * float3( 1.15, 0.85, 0.75 ), glow * 0.35 );
	float3 add = float3( OpenhoiFrontColour ) * glow * pulse * OpenhoiFrontStrength;
	float3 warmed = 1.0 - ( 1.0 - colour ) * ( 1.0 - add );
	if ( OpenhoiFlat > 0.0 )
	{
		// printed: a red band as wide on the screen at every height, its edge cut
		float wide = max( 2.8 * px, 0.26 );
		float3 band = lerp( before, float3( OpenhoiFrontColour ), ( 1.0 - smoothstep( wide - 0.6 * px, wide + 0.6 * px, d ) ) * step( 0.0001, 1.0 - v ) );
		warmed = lerp( warmed, band, OpenhoiFlat );
	}
	return warmed;
}

// The fog of war: what the player knows of each land province is the province colours' alpha (1 known, 0.5 little),
// read smoothly from the map of every province's colour which OpenHOI3 gives a land effect by this name; where little
// is known a slow grey fog drifts over the land.
texture OpenhoiCountryMap < string ResourceName = "Base.tga"; >;
sampler OpenhoiCountries =
sampler_state
{
	Texture = <OpenhoiCountryMap>;
	MinFilter = Linear;
	MagFilter = Linear;
	MipFilter = None;
	AddressU = Wrap;
	AddressV = Clamp;
};

float OpenhoiHash( float2 p )
{
	return frac( sin( dot( p, float2( 12.9898, 78.233 ) ) ) * 43758.5453 );
}

float OpenhoiNoise( float2 p )
{
	float2 i = floor( p );
	float2 f = p - i;
	f = f * f * ( 3.0 - 2.0 * f );
	return lerp( lerp( OpenhoiHash( i ), OpenhoiHash( i + float2( 1.0, 0.0 ) ), f.x ),
		lerp( OpenhoiHash( i + float2( 0.0, 1.0 ) ), OpenhoiHash( i + float2( 1.0, 1.0 ) ), f.x ), f.y );
}

// How far out the camera is for the fog of war: 0 near, 1 at the heights where the country names show - where the fog
// fades away, the map read as the political map it is from there.
float OpenhoiFogGone( float px )
{
	return smoothstep( 1.05, 1.5, px );
}

float3 OpenhoiFog( float3 colour, float2 world, float px )
{
	float known = tex2D( OpenhoiCountries, float2( world.x / MapWidth, world.y / MapHeight ) ).a;
	float little = saturate( ( 1.0 - known ) * 2.0 );
	float2 p = world / 90.0 + OpenhoiTime * float2( 0.012, 0.012 * 0.4 );
	float cloud = OpenhoiNoise( p ) * 0.55 + OpenhoiNoise( p * 2.3 + 7.1 ) * 0.3 + OpenhoiNoise( p * 5.1 - 3.7 ) * 0.15;
	// printed: the paper left bare over what is little known, one flat tint of it ending where the province does
	little = lerp( little, step( 0.5, little ), OpenhoiFlat );
	cloud = lerp( cloud, 0.7, OpenhoiFlat );
	return lerp( colour, float3( OpenhoiFogColour ), little * OpenhoiFogAmount * ( 0.45 + 0.75 * cloud ) * ( 1.0 - OpenhoiFogGone( px ) ) );
}

// Occupied land: the owner's colour in thin diagonal stripes over the holder's, fixed to the map.
float OpenhoiStripe( float2 world )
{
	float t = ( world.x - world.y ) / OpenhoiStripeEvery;
	float aa = max( fwidth( t ), 0.0001 );
	return 1.0 - smoothstep( OpenhoiStripeShare - aa, OpenhoiStripeShare + aa, frac( t ) );
}

// Which provinces are selected, which OpenHOI3 gives a land effect by this name - a byte a province, laid out as the
// lookups - and its clock: a selected province's edge glows, pulsing.
texture OpenhoiSelection < string ResourceName = "Base.tga"; >;
sampler OpenhoiSelected =
sampler_state
{
	Texture = <OpenhoiSelection>;
	MinFilter = Point;
	MagFilter = Point;
	MipFilter = None;
	AddressU = Clamp;
	AddressV = Clamp;
};
float OpenhoiTime;
// 1 while the political map mode is shown, 0 in every other: our look is the owners' colours', the other modes drawn as
// the original draws them, with the selection's glow and the night, and their borders the original's lines
float OpenhoiPolitical;

// Which province each map pixel is, which OpenHOI3 gives a land effect by this name - the number's low byte in red, its
// high in green, as the lookups are laid out: the selection read pixel by pixel along the province's true edge, where
// the land's mesh carries the province only coarsely.
texture OpenhoiProvinceIds < string ResourceName = "Base.tga"; >;
sampler OpenhoiProvinceId =
sampler_state
{
	Texture = <OpenhoiProvinceIds>;
	MinFilter = Point;
	MagFilter = Point;
	MipFilter = None;
	AddressU = Wrap;
	AddressV = Clamp;
};

// The selection's mark of the province a map pixel is: 1 a province selected, a half a whole country, nought none.
float OpenhoiMarkAt( float2 cell )
{
	float2 id = tex2D( OpenhoiProvinceId, float2( ( cell.x + 0.5 ) / MapWidth, ( cell.y + 0.5 ) / MapHeight ) ).rg;
	return tex2D( OpenhoiSelected, ( floor( id * 255.0 + 0.5 ) + 0.5 ) / 256.0 ).r;
}

// A pixel's distance to the selection's edge, more than nought where it is selected: to the nearest province border or
// coast for a province, to the nearest border between colours or coast for a whole country.
float OpenhoiSelectedSide( float2 cell, float whole )
{
	float4 t = OpenhoiTexel( cell );
	float coast = abs( OpenhoiShore( t.b ) );
	float d = lerp( min( t.g * 7.96875, coast ), min( lerp( 48.0, OpenhoiFar( t.r ), OpenhoiFieldsFresh ), coast ), whole );
	return d * ( step( 0.25, OpenhoiMarkAt( cell ) ) * 2.0 - 1.0 );
}

float3 OpenhoiGlow( float3 colour, float2 world, float4 b, float px )
{
	// Read as the borders are, between the four nearest pixels, so that the selection's edge runs where the province's
	// border is drawn and not in the map's pixel steps. 1 a province selected, its own edge lit; a half a whole country
	// (the lobby's nation), only its outer edge lit - its borders with other countries and its coast.
	float2 p = world - 0.5;
	float2 i = floor( p );
	float2 f = p - i;
	float any = max( max( OpenhoiMarkAt( i ), OpenhoiMarkAt( i + float2( 1, 0 ) ) ),
		max( OpenhoiMarkAt( i + float2( 0, 1 ) ), OpenhoiMarkAt( i + float2( 1, 1 ) ) ) );
	float whole = step( 0.25, any ) * step( any, 0.75 );
	float sd = lerp( lerp( OpenhoiSelectedSide( i, whole ), OpenhoiSelectedSide( i + float2( 1, 0 ), whole ), f.x ),
		lerp( OpenhoiSelectedSide( i + float2( 0, 1 ), whole ), OpenhoiSelectedSide( i + float2( 1, 1 ), whole ), f.x ), f.y );
	float inside = step( 0.25, any ) * smoothstep( -0.5 * px, 0.5 * px, sd );
	float w = max( 5 * px, 0.35 );
	float pulse = 0.75 + 0.25 * sin( OpenhoiTime * 3.0 );
	float strength = lerp( 1.0, 1.0, whole );
	// a band along the edge, falling off sharply, about as wide on the screen at every height - a province is only a
	// dozen map pixels across, so a long tail would fill it
	float e = max( sd, 0.0 );
	float band = exp( -( e * e ) / ( w * w ) );
	return colour + float3( OpenhoiSelectionColour ) * inside * ( band * pulse * strength + 0.02 * ( 1.0 - whole ) );
}

// How far a point is from its country's edge - a border with another country, or the coast as the land draws it.
float OpenhoiEdgeDistance( float4 b )
{
	return min( lerp( 48.0, b.x, OpenhoiFieldsFresh ), max( b.w - 0.0, 0.0 ) );
}

// How much a point's country colour gathers toward its edge: 0 well within, 1 on it.
float OpenhoiEdge( float edge, float px )
{
	float width = max( 2.5, 18 * px );
	return pow( 1.0 - saturate( edge / width ), 1.6 );
}

// The edges drawn over a point's colour: along every country's edge, the coast's too, its own colour darkened in a band
// and a darker line on the edge itself, at about the same width on the screen at every height; a province's border a
// faint line, gone when far.
float3 OpenhoiLines( float3 colour, float edge, float provinceDistance, float px )
{
	float bw = max( 2.5, 7 * px );
	float band = 1.0 - saturate( edge / bw );
	colour *= lerp( 1.0, 1.0, band * band );
	float hc = max( 1.0 * px, 0.3 );
	float country = 1.0 - smoothstep( hc - 0.5 * px, hc + 0.5 * px, edge );
	float hp = max( 0.5 * px, 0.14 );
	float province = ( 1.0 - smoothstep( hp - 0.5 * px, hp + 0.5 * px, provinceDistance ) ) * ( 1.0 - smoothstep( 0.45, 0.45 * 2.0, px ) );
	colour = lerp( colour, colour * OpenhoiProvinceDark, province * 0.8 );
	return lerp( colour, colour * 0.38, country * 0.0 );
}

float3 OpenhoiPaperLand( float3 colour, float3 one, float3 two, float stripe, float3 ground )
{
	float3 a = abs( one - OpenhoiOriginalPaper );
	float3 b = abs( two - OpenhoiOriginalPaper );
	float paper = lerp( step( max( a.r, max( a.g, a.b ) ), 0.006 ), step( max( b.r, max( b.g, b.b ) ), 0.006 ), stripe );
	return lerp( colour, OpenhoiOriginalPaper * saturate( 0.50 + 0.65 * dot( ground, GREYIFY ) ), paper );
}

// The original's red line between two countries (OpenhoiOriginal), dark along its sides, as wide on the screen at every height; a coast has none.
float3 OpenhoiRedLine( float3 colour, float4 field, float px )
{
	float away = lerp( 48.0, field.x, OpenhoiFieldsFresh );
	float wide = max( 1.1 * px, 0.24 );
	float by = 1.0 - smoothstep( wide + 0.4 * px, wide + 1.6 * px, away );
	float line = 1.0 - smoothstep( wide - 0.6 * px, wide + 0.4 * px, away );
	float land = smoothstep( 0.5 * px, 1.5 * px, field.w );
	float3 before = colour;
	colour = lerp( colour, colour * 0.45, by * land );
	return lerp( before, lerp( colour, OpenhoiOriginalLine, line * land * 0.92 ), 1.0 - OpenhoiOriginalDashes );
}

// The ground's own colours: the colour map without its shading, which OpenHOI3 gives a land effect by this texture's
// name - green and brown and sand and snow over the whole world - with the terrain's pictures laid over it as detail.
texture OpenhoiGround < string ResourceName = "colormap_no_shadow.dds"; >;
sampler OpenhoiGroundMap =
sampler_state
{
	Texture = <OpenhoiGround>;
	MinFilter = Linear;
	MagFilter = Linear;
	MipFilter = Linear;
	AddressU = Wrap;
	AddressV = Wrap;
};

// How close the camera is: 0 from the middle heights out, 1 near the ground - by how many map pixels a screen pixel is.
float OpenhoiClose( float px )
{
	return smoothstep( 0.45, 0.12, px );
}

float3 OpenhoiEarth( float2 uv, float3 detail, float px )
{
	float3 n = pow( tex2D( OpenhoiGroundMap, uv ).rgb, 1.4 );
	// the snow, the steppe and the desert held down, so that no ground washes a country's colour out
	n = n / ( n + 0.45 ) * ( 1.0 + 0.45 ) * 0.62;
	float l = dot( detail, GREYIFY );
	float3 far = n * lerp( 1.0, l / 0.5, 0.45 );
	// near the ground the terrain's own pictures - fields, forest, rock - the natural map only toning them, which is
	// blurred at that height (a texel is three map pixels)
	float3 near = detail * 1.0 * lerp( float3( 1.0, 1.0, 1.0 ), n / max( dot( n, GREYIFY ), 0.05 ) * 0.5 + 0.5, 0.5 );
	return lerp( far, near, OpenhoiClose( px ) * 0.85 );
}

float3 OpenhoiCountry( float3 country, float3 ground, float known, float rim, float edge, float px )
{
	float g = dot( ground, GREYIFY );
	float3 earth = ( float3( g, g, g ) + ( ground - float3( g, g, g ) ) * OpenhoiGroundSaturation ) * OpenhoiGroundLight * OpenhoiGroundTone;
	float k = dot( country, GREYIFY );
	float3 tint = saturate( float3( k, k, k ) + ( country - float3( k, k, k ) ) * OpenhoiTintSaturation );
	float3 ghost = lerp( tint, float3( k, k, k ), OpenhoiGhostGrey ) * OpenhoiGhostDark;
	tint = lerp( ghost, tint, max( saturate( ( known - 0.5 ) * 4.0 ), OpenhoiFogGone( px ) ) );
	// within, the tint multiplied into the lit ground, the ground showing through; toward the edge the country's own
	// colour, deepening and darkening, as itself on the edge
	float3 shaded = tint * ( OpenhoiTintFloor + OpenhoiTintGain * g );
	float3 body = lerp( earth, shaded, lerp( OpenhoiInner, OpenhoiInnerClose, OpenhoiClose( px ) ) );
	float3 c = lerp( body, tint * OpenhoiRimDark, rim * OpenhoiRim );
	// and on the edge a band of the country's own colour, solid and much darker, about as wide on the screen at every
	// height: two such bands meeting are the border, one along the coast and on each bank of a river along a border
	float pad = max( 3.0 * px, 0.7 );
	float inBand = 1.0 - smoothstep( pad - 0.5 * px, pad + 0.5 * px, edge );
	c = lerp( c, tint * OpenhoiBandDark, inBand );
	return c * OpenhoiLight;
}

// The lamp over the table: how much light lies on the land, which OpenHOI3 gives a land effect by these names where the map
// look has a lamp - run out softly over the land about it, and each province's own, laid out as the lookups; each two, the
// light so far and the light to come to, and OpenhoiLightShare how far it has come. The player's own land is lit to its very
// border, his friends' nearly; what he only sees across a border lies in the light's edge.
texture OpenhoiLight < string ResourceName = "Base.tga"; >;
sampler OpenhoiLightMap =
sampler_state
{
	Texture = <OpenhoiLight>;
	MinFilter = Linear;
	MagFilter = Linear;
	MipFilter = None;
	AddressU = Wrap;
	AddressV = Clamp;
};
texture OpenhoiLightOf < string ResourceName = "Base.tga"; >;
sampler OpenhoiLightOfProvince =
sampler_state
{
	Texture = <OpenhoiLightOf>;
	MinFilter = Point;
	MagFilter = Point;
	MipFilter = None;
	AddressU = Clamp;
	AddressV = Clamp;
};
float OpenhoiLightShare;

float3 OpenhoiLampOn( float3 colour, float2 world, float2 province )
{
	if ( OpenhoiLamplight > 0.0 )
	{
		float2 soft = tex2D( OpenhoiLightMap, float2( world.x / MapWidth, world.y / MapHeight ) ).rg;
		float2 own = tex2D( OpenhoiLightOfProvince, province ).rg;
		own *= smoothstep( 0.45, 0.6, own );
		float2 both = max( soft, own );
		float lit = lerp( both.x, both.y, OpenhoiLightShare );
		float grey = dot( colour, GREYIFY );
		colour = lerp( lerp( colour, float3( grey, grey, grey ), OpenhoiDuskGrey ) * OpenhoiDusk, colour * OpenhoiLamp, lit );
		colour /= 1.0 + max( max( colour.r, max( colour.g, colour.b ) ) - 0.5, 0.0 ) * OpenhoiLampKnee;
	}
	return colour;
}

float3 OpenhoiBoardOn( float3 colour, float3 country, float edge, float province, float px )
{
	if ( OpenhoiBoard > 0.0 )
	{
		float3 light = lerp( OpenhoiBoardLight, country / max( max( country.r, max( country.g, country.b ) ), 0.05 ), OpenhoiBoardOwn );
		// a country whose own colour is dark has the dimmer line: neighbours of one hue are told apart by it
		light *= 0.62 + 0.38 * saturate( max( country.r, max( country.g, country.b ) ) * 1.25 );
		float hp = max( 0.5 * px, 0.12 );
		float thin = ( 1.0 - smoothstep( hp - 0.5 * px, hp + 0.5 * px, province ) ) * ( 1.0 - smoothstep( 0.45, 0.9, px ) );
		colour += light * thin * OpenhoiBoardProvinces;
		float wide = max( 0.8 * px, OpenhoiBoardCut );
		float cut = 1.0 - smoothstep( wide - 0.5 * px, wide + 0.5 * px, edge );
		colour += light * exp( -edge / max( OpenhoiBoardReach * px, 0.8 ) ) * 0.26 * OpenhoiBoard;
		colour = lerp( colour, light * 0.92, cut * 0.80 * saturate( OpenhoiBoard ) );
	}
	return colour;
}

float3 OpenhoiPhotoOn( float3 colour, float4 field, float px )
{
	if ( OpenhoiBoardPhoto > 0.0 )
	{
		float l = saturate( dot( colour, GREYIFY ) * OpenhoiBoardPhotoGain );
		l = l * ( 0.60 + 0.40 * l );
		colour = lerp( colour * OpenhoiBoardPhotoGain, lerp( OpenhoiBoardPhotoDark, OpenhoiBoardPhotoLight, l ), OpenhoiBoardPhoto );
		colour = OpenhoiBoardOn( colour, OpenhoiBoardLight, max( field.w, 0.0 ), 48.0, px );
	}
	return colour;
}

// Every other map mode on a situation board: what it says it says in colours, which stay; the grey land about them goes into the board's dark.
float3 OpenhoiPlainOn( float3 colour, float4 field, float px )
{
	if ( OpenhoiBoard > 0.0 )
	{
		float said = saturate( ( max( colour.r, max( colour.g, colour.b ) ) - min( colour.r, min( colour.g, colour.b ) ) ) * 5.0 - 0.15 );
		float l = saturate( dot( colour, GREYIFY ) );
		colour = lerp( lerp( OpenhoiBoardPhotoDark, OpenhoiBoardPhotoLight, l * ( 0.25 + 0.40 * l ) ), colour * 0.86, said );
		colour = OpenhoiBoardOn( colour, OpenhoiBoardLight, max( field.w, 0.0 ), 48.0, px );
	}
	return colour;
}
#endif

#ifdef OPENHOI3_MAP_COLOURS
// A map mode's colours printed (OpenhoiPrint): the ground bare paper, a province the mode has a colour for in a flat ink of it,
// one it has only a grey for left paper, a little darker the darker the grey.
float3 OpenhoiPrintedMode( float3 colour, float3 ground )
{
	float tone = saturate( ( dot( ground, GREYIFY ) - OpenhoiPrintLow ) / ( OpenhoiPrintHigh - OpenhoiPrintLow ) );
	float3 paper = lerp( OpenhoiPrintMiddle, OpenhoiPrintLight, smoothstep( 0.15, 0.55, tone ) );
	float high = max( colour.r, max( colour.g, colour.b ) );
	float inked = smoothstep( 0.05, 0.20, high - min( colour.r, min( colour.g, colour.b ) ) );
	float3 ink = lerp( lerp( colour, dot( colour, GREYIFY ), 0.18 ), OpenhoiPrintLight, 0.22 ) * lerp( 0.86, 1.0, smoothstep( 0.15, 0.55, tone ) );
	return lerp( paper * lerp( 0.78, 1.0, saturate( high * 1.8 ) ), ink, inked * 0.92 );
}
#endif

// Shader that seems to be used for the Political map mode, and maybe others -Marnemnan

float4 PixelShader_Map2_0_General( VS_MAP_OUTPUT v ) : COLOR
{

	TILE_STRUCT s;
    s.vTexCoord1 = v.vTexCoord1;
    s.vColorTexCoord = v.vColorTexCoord;
    s.vTerrainIndexColor = v.vTerrainIndexColor;
    s.vTexCoord0 = v.vTexCoord0.xy;

    float4 TerrainColor = GenerateTiles( s );
#ifdef OPENHOI3_MAP_COLOURS
	float4 TerrainOwn = TerrainColor;
#endif

    float Grey = dot( TerrainColor.rgb, GREYIFY );
 	TerrainColor.rgb = Grey;
	TerrainColor *= White;

	float2 vProvinceUV = v.vProvinceId + 0.5f;
    vProvinceUV /= PROVINCE_LOOKUP_SIZE;

	float4 Color1 = tex2D( GeneralTexture, vProvinceUV ) - 0.7;
	float4 Color2 = tex2D( GeneralTexture2, vProvinceUV ) - 0.7;

	float vColor = tex2D( StripesTexture, v.vTerrainTexCoord ).a;
	//float4 Color = Color2 * vColor + Color1 * ( 1.0 - vColor );
	float4 Color = lerp(Color1, Color2, vColor);

	//float4 OutColor;
	//OutColor.rgb = Color.rgb;
	//OutColor.a = 1;

	Color.rgb = lerp(TerrainColor.rgb, Color.rgb, 0.3);
	Color.rgb *= COLOR_LIGHTNESS;

#ifdef OPENHOI3_MAP_COLOURS
	float2 World = v.vTexCoord0.xy;
	float4 Mixed = lerp( Color1, Color2, OpenhoiStripe( World ) ) + 0.7;
	float Px = 0.5 * ( fwidth( World.x ) + fwidth( World.y ) );
	float4 Field = OpenhoiBorders( World );
	// the coast smooth: the land given up where it runs past the smoothed line between land and sea
	clip( Field.w - 0.0 );
	float Edge = OpenhoiEdgeDistance( Field );
	float4 Own = Color;
	if ( OpenhoiPrint > 0.0 )
	{
		Own.rgb = lerp( Own.rgb, OpenhoiPrintedMode( lerp( Color1, Color2, OpenhoiStripe( World ) ).rgb + 0.7, TerrainOwn.rgb ), OpenhoiPrint );
	}
	Color.rgb = OpenhoiCountry( Mixed.rgb, OpenhoiEarth( v.vTexCoord1, TerrainOwn.rgb, Px ), Mixed.a, OpenhoiEdge( Edge, Px ), Edge, Px );
	Color.rgb *= OpenhoiShade( World );
	Color.rgb = OpenhoiLines( Color.rgb, Edge, Field.y, Px );
	Color.rgb = OpenhoiLampOn( Color.rgb, World, vProvinceUV );
	Color.rgb = OpenhoiBoardOn( Color.rgb, Mixed.rgb, Edge, Field.y, Px );
	Color.rgb = OpenhoiFog( Color.rgb, World, Px );
	Color.rgb = OpenhoiGlow( Color.rgb, World, Field, Px );
	Color.rgb = OpenhoiNight( Color.rgb, World );
	Color.rgb = OpenhoiFront( Color.rgb, World, Edge, Px );
	if ( OpenhoiOriginal * OpenhoiPolitical > 0.0 )
	{
		Own.rgb = OpenhoiPaperLand( Own.rgb, Color1.rgb + 0.7, Color2.rgb + 0.7, vColor, TerrainOwn.rgb );
		Own.rgb = OpenhoiRedLine( Own.rgb, Field, Px );
	}
	float3 Plain = OpenhoiNight( OpenhoiGlow( OpenhoiPlainOn( Own.rgb, Field, Px ), World, Field, Px ), World );
	Color.rgb = lerp( Plain, Color.rgb, OpenhoiPolitical * ( 1.0 - OpenhoiOriginal ) );
	Color.a = lerp( Own.a, lerp( TerrainColor.a, 0.3, 0.3 ), OpenhoiPolitical );
#endif
	return Color;
}


float4 PixelShader_Map2_0_General_Low( VS_MAP_OUTPUT v ) : COLOR
{
	float4 ColorColor = tex2D( ColorTexture, v.vTexCoord1 ); //Coordinates for colormap

    //float Grey = dot( ColorColor.rgb, GREYIFY );
 	//ColorColor.rgb = Grey;
	//ColorColor *= White;
    float2 vProvinceUV = v.vProvinceId + 0.5f;
    vProvinceUV /= PROVINCE_LOOKUP_SIZE;
   	float4 Color1 = tex2D( GeneralTexture, vProvinceUV ) - 0.7;
	float4 Color2 = tex2D( GeneralTexture2, vProvinceUV ) - 0.7;

	float vColor = tex2D( StripesTexture, v.vTerrainTexCoord ).a;
	float4 Color = Color2 * vColor + Color1 * ( 1.0 - vColor );

	float4 OverlayColor = tex2D( OverlayTexture, v.vColorTexCoord );
	//return OverlayColor;

	float4 OutColor;
	OutColor.r = OverlayColor.r < .5 ? (2 * OverlayColor.r * Color.r) : (1 - 2 * (1 - OverlayColor.r) * (1 - Color.r));
	OutColor.g = OverlayColor.r < .5 ? (2 * OverlayColor.g * Color.g) : (1 - 2 * (1 - OverlayColor.g) * (1 - Color.g));
	OutColor.b = OverlayColor.b < .5 ? (2 * OverlayColor.b * Color.b) : (1 - 2 * (1 - OverlayColor.b) * (1 - Color.b));
	OutColor.a = Color.a * OverlayColor.a;



	//OutColor.rgb = (Color.rgb + OverlayColor*2.0f)/2.0f;
	//OutColor.a = 1;

	OutColor.rgb = lerp(ColorColor.rgb, float3(OutColor.r,OutColor.g,OutColor.b), 0.3);

	OutColor.rgb *= COLOR_LIGHTNESS;

	//float Grey = dot( OutColor.rgb, float3( 0.212671f, 0.715160f, 0.072169f ) );
    //OutColor.rgb = lerp( OutColor.rgb, Grey.rrr, DESATURATION );

#ifdef OPENHOI3_MAP_COLOURS
	OutColor.rgb = lerp( OutColor.rgb, OpenhoiCountry( Color.rgb + 0.7, ColorColor.rgb, Color.a + 0.7, 0.5, 48.0, 1.0 ), OpenhoiPolitical * ( 1.0 - OpenhoiOriginal ) );
#endif
	return OutColor;
}


float4 PixelShader_Map2_0( VS_MAP_OUTPUT v ) : COLOR
{

    TILE_STRUCT s;
    s.vTexCoord1 = v.vTexCoord1;
    s.vColorTexCoord = v.vColorTexCoord;
    s.vTerrainIndexColor = v.vTerrainIndexColor;
    s.vTexCoord0 = v.vTexCoord0.xy;

    float4 OutColor = GenerateTiles( s );

	OutColor.rgb *= LIGHTNESS;

	float2 vProvinceUV = v.vProvinceId + 0.5f;
    vProvinceUV /= PROVINCE_LOOKUP_SIZE;

	float4 FogColor = tex2D( GeneralTexture, vProvinceUV );
#ifdef OPENHOI3_MAP_COLOURS
	float3 Printed = OutColor.rgb;
	if ( OpenhoiPrint > 0.0 )
	{
		float tone = saturate( ( dot( OutColor.rgb, GREYIFY ) - OpenhoiPrintLow ) / ( OpenhoiPrintHigh - OpenhoiPrintLow ) );
		Printed = lerp( OpenhoiPrintDark, OpenhoiPrintMiddle, smoothstep( 0.22, 0.38, tone ) );
		Printed = lerp( Printed, OpenhoiPrintLight, smoothstep( 0.55, 0.74, tone ) );
		float grey = max( dot( OutColor.rgb, GREYIFY ), 0.05 );
		Printed *= lerp( float3( 1.0, 1.0, 1.0 ), OutColor.rgb / grey, OpenhoiPrintOwn );
		Printed *= OpenhoiShade( v.vTexCoord0.xy ) * lerp( OpenhoiPrintUnseen, 1.0, FogColor.r );
		Printed += FogColor.g;
	}
#endif

	//Winter
	//float Grey = dot( OutColor.rgb, GREYIFY );
	//OutColor.rgb = lerp( OutColor.rgb, Grey.rrr, FogColor.b );
	//OutColor.rgb += FogColor.bbb * 0.3;

	// FOW /////////////////
	OutColor.rgb *= lerp(0.4, 1.0, FogColor.r); // Reduced FOW darkness OutColor.rgb *= lerp(0.0, 1.0, FogColor.r);
	OutColor.rgb += FogColor.g;
	///////////////////
#ifdef OPENHOI3_MAP_COLOURS
	OutColor.rgb = lerp( OutColor.rgb, Printed, OpenhoiPrint );
#endif

	//return float4(FogColor.rrr,1);
#ifdef OPENHOI3_MAP_COLOURS
	float2 GlowWorld = v.vTexCoord0.xy;
	float4 GlowField = OpenhoiBorders( GlowWorld );
	float GlowPx = 0.5 * ( fwidth( GlowWorld.x ) + fwidth( GlowWorld.y ) );
	OutColor.rgb = OpenhoiPhotoOn( OutColor.rgb, GlowField, GlowPx );
	OutColor.rgb = OpenhoiGlow( OutColor.rgb, GlowWorld, GlowField, GlowPx );
	OutColor.rgb = OpenhoiNight( OutColor.rgb, GlowWorld );
#endif
	return OutColor;
}

///////////////////////////////////////////////////////////////////////////////////////
// Beach shader
///////////////////////////////////////////////////////////////////////////////////////


VS_OUTPUT_BEACH VertexShader_Beach_General(const VS_INPUT_BEACH v )
{
	float4 vPosition = float4( v.vPosition.x, LAND_ALT, v.vPosition.y, 1 );

	VS_OUTPUT_BEACH Out = (VS_OUTPUT_BEACH)0;
	float4x4 WorldView = mul(WorldMatrix, ViewMatrix);
	float3 P = mul(vPosition, (float4x3)WorldView);
	Out.vPosition  = mul(float4(P, 1), ProjectionMatrix);

	//float3 VertexNormal = mul( v.vNormal, WorldMatrix );

	//float3 direction = normalize( LightDirection );
	//Out.vLightIntensity.xy = max( dot( VertexNormal, -direction ), 0.5f );
	Out.vLightIntensity.z = vPosition.y;

	float4 WorldPosition = mul( vPosition, AbsoluteWorldMatrix );
	Out.vColorTexCoord.xy = float2( WorldPosition.x/BorderWidth, WorldPosition.z/BorderHeight );

	float2 TerrainCoord = WorldPosition.xz;
	TerrainCoord += 0.5;
	TerrainCoord /= 8.0;
	Out.vTexCoordBase  = TerrainCoord;

	Out.vBorderTexCoord0 = float2( vPosition.x/BorderWidth, vPosition.z/BorderHeight );

	Out.vProvinceIndexCoord = v.vTerrainIndexColor;

	Out.vBorderTexCoord0.xy = float2( WorldPosition.x/X_TILE_STRETCH_FACTOR, WorldPosition.z/Y_TILE_STRETCH_FACTOR );
	Out.vTexCoordBase.xy = float2( WorldPosition.x, WorldPosition.z );

	float WorldX = (ColorMapWidth * WorldPosition.x) / MapWidth;
	float WorldY = (ColorMapHeight * WorldPosition.z) / MapHeight;

	Out.vColorTexCoord.xy = float2( ( WorldX + X_OFFSET)/ColorMapTextureWidth, (WorldY + Z_OFFSET)/ColorMapTextureHeight );

	Out.vTerrainIndexColor.x = ((WorldPosition.x - TerrainIndexOffsetX) + X_MAGIC) / TerrainIndexSizeX;
	Out.vTerrainIndexColor.y = ((WorldPosition.z - TerrainIndexOffsetY) + Y_MAGIC) / TerrainIndexSizeY;


	Out.vTerrainIndexColor = clamp(Out.vTerrainIndexColor,0.0,1.0);

	Out.vBorderOffsetColor = v.vTerrainIndexColor;

	float2 StripeTerrainCoord = WorldPosition.xz;
	StripeTerrainCoord += 0.5;
	StripeTerrainCoord /= 8.0;
	Out.vTerrainIndexColor.zw  = StripeTerrainCoord;

	return Out;
}

float4 PixelShader_Beach_General( VS_OUTPUT_BEACH v ) : COLOR
{

	TILE_STRUCT s;
    	s.vTexCoord1 = v.vColorTexCoord;
    	s.vColorTexCoord = v.vBorderTexCoord0;
    	s.vTerrainIndexColor = v.vTerrainIndexColor;
    	s.vTexCoord0 = v.vTexCoordBase;

    	float4 y1 = GenerateTiles( s );
#ifdef OPENHOI3_MAP_COLOURS
	float4 BeachOwn = y1;
#endif

    	/////////////////

    	float Grey = dot( y1.rgb, GREYIFY );
 	y1.rgb = Grey * White;

	float2 borderoffset = v.vBorderOffsetColor.rg + float2(-0.001/256,0);
	float4 Color1 = tex2D( GeneralTexture, borderoffset );
	float4 Color2 = tex2D( GeneralTexture2, borderoffset );

	float vColor = tex2D( StripesTexture, v.vTerrainIndexColor ).a;
	float4 Color = lerp( Color1, Color2, vColor ) - 0.7;

	Color = lerp(y1, Color, 0.3);
	Color.rgb *= COLOR_LIGHTNESS;
#ifdef OPENHOI3_MAP_COLOURS
	float4 Mixed = lerp( Color1, Color2, OpenhoiStripe( v.vTexCoordBase ) );
	float2 World = v.vTexCoordBase;
	float Px = 0.5 * ( fwidth( World.x ) + fwidth( World.y ) );
	float4 Field = OpenhoiBorders( World );
	// the coast smooth: the land given up where it runs past the smoothed line between land and sea
	clip( Field.w - 0.0 );
	float Edge = OpenhoiEdgeDistance( Field );
	float4 Own = Color;
	if ( OpenhoiPrint > 0.0 )
	{
		Own.rgb = lerp( Own.rgb, OpenhoiPrintedMode( lerp( Color1, Color2, OpenhoiStripe( World ) ).rgb, BeachOwn.rgb ), OpenhoiPrint );
	}
	Color.rgb = OpenhoiCountry( Mixed.rgb, OpenhoiEarth( v.vColorTexCoord, BeachOwn.rgb, Px ), Mixed.a, OpenhoiEdge( Edge, Px ), Edge, Px );
	Color.rgb *= OpenhoiShade( World );
	Color.rgb = OpenhoiLines( Color.rgb, Edge, Field.y, Px );
	Color.rgb = OpenhoiLampOn( Color.rgb, World, borderoffset );
	Color.rgb = OpenhoiBoardOn( Color.rgb, Mixed.rgb, Edge, Field.y, Px );
	Color.rgb = OpenhoiFog( Color.rgb, World, Px );
	Color.rgb = OpenhoiGlow( Color.rgb, World, Field, Px );
	Color.rgb = OpenhoiNight( Color.rgb, World );
	Color.rgb = OpenhoiFront( Color.rgb, World, Edge, Px );
	if ( OpenhoiOriginal * OpenhoiPolitical > 0.0 )
	{
		Own.rgb = OpenhoiPaperLand( Own.rgb, Color1.rgb, Color2.rgb, vColor, BeachOwn.rgb );
		Own.rgb = OpenhoiRedLine( Own.rgb, Field, Px );
	}
	float3 Plain = OpenhoiNight( OpenhoiGlow( OpenhoiPlainOn( Own.rgb, Field, Px ), World, Field, Px ), World );
	Color.rgb = lerp( Plain, Color.rgb, OpenhoiPolitical * ( 1.0 - OpenhoiOriginal ) );
	Color.a = lerp( Own.a, lerp( y1.a, 0.3, 0.3 ), OpenhoiPolitical );
#endif
	return Color;
}


float4 PixelShader_Beach_General_Low( VS_OUTPUT_BEACH v ) : COLOR
{
	float4 Color = tex2D( GeneralTexture, v.vProvinceIndexCoord ) - 0.7;

	float4 OutColor;
	OutColor.rgb = Color.rgb;
	OutColor.a = 1;

	float4 ColorColor = tex2D( ColorTexture, v.vColorTexCoord ); //Coordinates for colormap

	OutColor.rgb = lerp(ColorColor.rgb, float3(OutColor.r,OutColor.g,OutColor.b), 0.3);

	OutColor.rgb *= COLOR_LIGHTNESS;

#ifdef OPENHOI3_MAP_COLOURS
	OutColor.rgb = lerp( OutColor.rgb, OpenhoiCountry( Color.rgb + 0.7, ColorColor.rgb, Color.a + 0.7, 1.0, 48.0, 1.0 ), OpenhoiPolitical * ( 1.0 - OpenhoiOriginal ) );
#endif
	return OutColor;
}

///////////////////////////////////////////////////////////////////////////////////////
// Border shader
/////////////////////////////////////////////////////////////////////////////////
struct VS_BORDER_OUTPUT
{
    float4  vPosition : POSITION;
    float4  vUV_ProvUV : TEXCOORD0;
    float4 vBorderOffsetColor : TEXCOORD1;
#ifdef OPENHOI3_MAP_COLOURS
    float2 vOpenhoiWorld : TEXCOORD2;
#endif
};

#define MAX_HALF_SIZE 1000.0f
#define HALF_PIXEL 0.5f
#define BORDER_PADDING_OFFSET 0.02f;

VS_BORDER_OUTPUT VertexShader_Map_Border(const VS_BORDER_INPUT v )
{
	VS_BORDER_OUTPUT Out;

	float2 vSign = sign( v.vPositionBorderLookup.xy );
	Out.vUV_ProvUV.xy = saturate( vSign );
	Out.vUV_ProvUV.x *= 1.0f - 2 * BORDER_PADDING_OFFSET;
	Out.vUV_ProvUV.x += BORDER_PADDING_OFFSET;
	Out.vUV_ProvUV.x *= 0.8 / 32;
	Out.vUV_ProvUV.y *= 0.25f - 2 * BORDER_PADDING_OFFSET;
	Out.vUV_ProvUV.y += BORDER_PADDING_OFFSET;

	vSign *= -MAX_HALF_SIZE;
	vSign += HALF_PIXEL + v.vPositionBorderLookup.xy;
	float4 vPosition = float4( vSign.x , LAND_ALT + 0.02, vSign.y, 1 ); // Increase z slightly to remove z-fighting

	float4x4 WorldView = mul(WorldMatrix, ViewMatrix);
	float3 P = mul(vPosition, (float4x3)WorldView);

	Out.vPosition  = mul(float4(P, 1), ProjectionMatrix);

	Out.vUV_ProvUV.zw = v.vPositionBorderLookup.zw;
	Out.vBorderOffsetColor = v.vBorderOffsetColor;
#ifdef OPENHOI3_MAP_COLOURS
	Out.vOpenhoiWorld = mul( vPosition, WorldMatrix ).xz;
#endif

	return Out;
}

#define BORDERLOOKUP_SIZE 512.0f

float4 PixelShader_Map2_0_Border( VS_BORDER_OUTPUT v ) : COLOR
{
	// Do some magic to transform the position to usable uv-coordinates
	float2 TexCoord = v.vUV_ProvUV.xy;

	float2 BorderUV = v.vUV_ProvUV.zw + 0.5f;
	BorderUV /= BORDERLOOKUP_SIZE;

	float4 BorderTypeColor = tex2D( BorderDirectionTexture, BorderUV );

	float2 TexCoord2 = TexCoord;
	float2 TexCoord3 = TexCoord;

	TexCoord.x += (v.vBorderOffsetColor.b * BorderTypeColor.b) + (BorderTypeColor.a * (1.0 - BorderTypeColor.b));
	TexCoord.y += BorderTypeColor.a * BorderTypeColor.b;
	float4 ProvinceBorder = tex2D( BorderTexture, TexCoord );

	TexCoord2.x += BorderTypeColor.r;
	TexCoord2.y += 0.25;
	float4 CountryBorder = tex2D( BorderTexture, TexCoord2 );

	TexCoord3.x += v.vBorderOffsetColor.a * BorderTypeColor.b + BorderTypeColor.g;
	TexCoord3.y += 0.5;
	TexCoord3.y += (BorderTypeColor.a * BorderTypeColor.b);

	float4 DiagBorder = tex2D( BorderTexture, TexCoord3 );

	ProvinceBorder.rgb *= ProvinceBorder.a;
	CountryBorder.rgb *= CountryBorder.a;
	DiagBorder.rgb *= DiagBorder.a;

	float4 OutColor = 0;

	OutColor.rgb = ProvinceBorder.rgb*ProvinceBorder.a;
	OutColor.a = max( ProvinceBorder.a, CountryBorder.a );
	OutColor.a = max( OutColor.a, DiagBorder.a );
	OutColor.rgb = CountryBorder.rgb * CountryBorder.a + OutColor.rgb*( 1.0f - CountryBorder.a );
	OutColor.rgb = max( OutColor.rgb, DiagBorder.rgb );

#ifdef OPENHOI3_MAP_COLOURS
	// on a situation board a country's red dashes are a line of the board's light
	OutColor.rgb = lerp( OutColor.rgb, OpenhoiBoardLight * 0.9, saturate( ( OutColor.r - max( OutColor.g, OutColor.b ) ) * 4.0 ) * saturate( OpenhoiBoard ) );
	// the political map of the first look has its lines from the distance fields; the original's (OpenhoiOriginal) has the original's own dark ones,
	// the provinces' thin and the regions' heavier, and its red dashes (OpenhoiOriginalDashes), or in their place the one line OpenhoiRedLine draws on the land
	if ( OpenhoiOriginal > 0.0 )
	{
		// no line past the smooth coast, where the land is given up too: it would hide the sea and leave a grey square there
		clip( OpenhoiBorders( v.vOpenhoiWorld ).w );
	}
	if ( OpenhoiOriginal * OpenhoiPolitical * OpenhoiOriginalDashes > 0.0 )
	{
		// all of the original's lines as they are; at night the dark ones darker, or dark land would swallow them, the red ones as dim as the land
		float dash = saturate( ( OutColor.r - max( OutColor.g, OutColor.b ) ) * 4.0 );
		OutColor.rgb *= 1.0 - lerp( 0.8, 0.3, dash ) * OpenhoiNightAt( float2( v.vOpenhoiWorld.x / MapWidth, v.vOpenhoiWorld.y / MapHeight ) );
	}
	else if ( OpenhoiOriginal * OpenhoiPolitical > 0.0 )
	{
		float red = step( 0.125, BorderTypeColor.a * BorderTypeColor.b );
		OutColor.rgb = max( ProvinceBorder.rgb * ProvinceBorder.a, DiagBorder.rgb );
		OutColor.a = max( ProvinceBorder.a, DiagBorder.a ) * ( 1.0 - red ) * ( 1.0 - CountryBorder.a );
		OutColor.a *= 1.0 - saturate( ( OutColor.r - max( OutColor.g, OutColor.b ) ) * 8.0 );
		// at night darker with the land, or dark land would swallow them
		OutColor.rgb *= 1.0 - 0.8 * OpenhoiNightAt( float2( v.vOpenhoiWorld.x / MapWidth, v.vOpenhoiWorld.y / MapHeight ) );
	}
	OutColor.a *= 1.0 - OpenhoiPolitical * ( 1.0 - OpenhoiOriginal );
#endif
	return OutColor;
}

////////////////////////////////////////////////////////////////////////////////////////////////////////////



////////////////////////////////////////////////////////////////////////////////////////////////////////////


VS_OUTPUT_BEACH VertexShader_Beach(const VS_INPUT_BEACH v )
{
	float4 vPosition = float4( v.vPosition.x, LAND_ALT, v.vPosition.y, 1 );

	VS_OUTPUT_BEACH Out = (VS_OUTPUT_BEACH)0;
	float4x4 WorldView = mul(WorldMatrix, ViewMatrix);
	float3 P = mul(vPosition, (float4x3)WorldView);
	Out.vPosition  = mul(float4(P, 1), ProjectionMatrix);

	//float3 VertexNormal = mul( v.vNormal, WorldMatrix );

	//float3 direction = normalize( LightDirection );
	//Out.vLightIntensity.xy = max( dot( VertexNormal, -direction ), 0.5f );
	Out.vLightIntensity.z = vPosition.y;

	float4 WorldPosition = mul( vPosition, AbsoluteWorldMatrix );

	Out.vBorderTexCoord0.xy = float2( WorldPosition.x/X_TILE_STRETCH_FACTOR, WorldPosition.z/Y_TILE_STRETCH_FACTOR );
	Out.vTexCoordBase.xy = float2( WorldPosition.x, WorldPosition.z );

	float WorldX = (ColorMapWidth * WorldPosition.x) / MapWidth;
	float WorldY = (ColorMapHeight * WorldPosition.z) / MapHeight;

	Out.vColorTexCoord.xy = float2( ( WorldX + X_OFFSET)/ColorMapTextureWidth, (WorldY + Z_OFFSET)/ColorMapTextureHeight );

	Out.vTerrainIndexColor.x = ((WorldPosition.x - TerrainIndexOffsetX) + X_MAGIC) / TerrainIndexSizeX;
	Out.vTerrainIndexColor.y = ((WorldPosition.z - TerrainIndexOffsetY) + Y_MAGIC) / TerrainIndexSizeY;

	Out.vTerrainIndexColor = clamp(Out.vTerrainIndexColor,0.0,1.0);
	Out.vBorderOffsetColor = v.vTerrainIndexColor;

	return Out;
}

float4 PixelShader_Beach( VS_OUTPUT_BEACH v ) : COLOR
{
	TILE_STRUCT s;
    s.vTexCoord1 = v.vColorTexCoord;
    s.vColorTexCoord = v.vBorderTexCoord0;
    s.vTerrainIndexColor = v.vTerrainIndexColor;
    s.vTexCoord0 = v.vTexCoordBase;

    float4 OutColor = GenerateTiles( s );

	// FOW /////////////////

	float3 FogColor = tex2D( GeneralTexture, v.vBorderOffsetColor.rg + float2(-0.001/256,0)).rgb;

	OutColor.rgb *= lerp(0.4, 1.0, FogColor.r); // Reduced FOW darkness OutColor.rgb *= lerp(0.0, 1.0, FogColor.r);
	OutColor.rgb += FogColor.g*1.1;
	////////////////

	//Winter
	float Grey = dot( OutColor.rgb, GREYIFY );
	OutColor.rgb = lerp( OutColor.rgb, Grey.rrr, FogColor.b );
	OutColor.rgb += float3(FogColor.b,FogColor.b,FogColor.b)*0.3;

	OutColor.rgb *= LIGHTNESS;
#ifdef OPENHOI3_MAP_COLOURS
	if ( OpenhoiBoardPhoto > 0.0 )
	{
		OutColor.rgb = OpenhoiPhotoOn( OutColor.rgb, OpenhoiBorders( v.vTexCoordBase ), 0.5 * ( fwidth( v.vTexCoordBase.x ) + fwidth( v.vTexCoordBase.y ) ) );
	}
#endif

	return OutColor;
}

////////////////////////////////////////////////////////////////////////////////////////////////////////////


VS_OUTPUT_PTI VertexShader_PTI(const VS_INPUT_PTI v )
{
	VS_OUTPUT_PTI Out = (VS_OUTPUT_PTI)0;
	float4x4 WorldView = mul(WorldMatrix, ViewMatrix);
	float3 P = mul(v.vPosition, (float4x3)WorldView);
	Out.vPosition  = mul(float4(P, 1), ProjectionMatrix);

	return Out;
}

float4 PixelShader_PTI( VS_OUTPUT_PTI v ) : COLOR
{
	return float4( 1, 1, 1, 1 );
}

////////////////////////////////////////////////////////////////////////////////////////////////////////////

VS_OUTPUT_TREE VertexShader_TREE(const VS_INPUT_TREE v )
{
	float4 vPosition = float4( v.vPosition, 1.0 );
	vPosition.y += LAND_ALT;
	VS_OUTPUT_TREE Out = (VS_OUTPUT_TREE)0;
	float4x4 WorldView = mul(WorldMatrix, ViewMatrix);
	float3 P = mul(vPosition, (float4x3)WorldView);

	Out.vPosition  = mul(float4(P, 1), ProjectionMatrix);
	float4 WorldPosition = mul( vPosition, AbsoluteWorldMatrix );
	Out.vTexCoordTI = float2( WorldPosition.x/BorderWidth, WorldPosition.z/BorderHeight );

	Out.vTexCoord = v.vTexCoord;

	return Out;
}

float4 PixelShader_TREE( VS_OUTPUT_TREE v ) : COLOR
{
	float4 OutColor = tex2D( TreeTexture, v.vTexCoord );
	OutColor.a *= vAlpha;

	return OutColor;
}

////////////////////////////////////////////////////////////////////////////////////////////////////////////

technique TerrainShader_Graphical
{
	pass p0
	{
		VertexShader = compile vs_1_1 VertexShader_Map();
		PixelShader = compile ps_2_0 PixelShader_Map2_0();
	}
}

technique TerrainShader_General
{
	pass p0
	{
		VertexShader = compile vs_1_1 VertexShader_Map_General();
		PixelShader = compile ps_2_0 PixelShader_Map2_0_General();
	}
}

technique TerrainShader_General_Low
{
	pass p0
	{
		VertexShader = compile vs_1_1 VertexShader_Map_General_Low();
		PixelShader = compile ps_2_0 PixelShader_Map2_0_General_Low();
	}
}

technique TerrainShader_Border
{
	pass p0
	{
		ALPHABLENDENABLE = True;
		SrcBlend = SRCALPHA;
		DestBlend = INVSRCALPHA;

		VertexShader = compile vs_1_1 VertexShader_Map_Border();
		PixelShader = compile ps_2_0 PixelShader_Map2_0_Border();
	}
}


technique BeachShader_Graphical
{
	pass p0
	{
		ALPHATESTENABLE = True;

		ALPHABLENDENABLE = True;
		SrcBlend = SRCALPHA;
		DestBlend = INVSRCALPHA;

		VertexShader = compile vs_1_1 VertexShader_Beach();
		PixelShader = compile ps_2_0 PixelShader_Beach();
	}
}


technique BeachShader_General
{
	pass p0
	{

		ALPHATESTENABLE = True;
		ALPHABLENDENABLE = True;
		SrcBlend = SRCALPHA;
		DestBlend = INVSRCALPHA;

		VertexShader = compile vs_1_1 VertexShader_Beach_General();
		PixelShader = compile ps_2_0 PixelShader_Beach_General();
	}
}

technique BeachShader_General_Low
{
	pass p0
	{
		VertexShader = compile vs_1_1 VertexShader_Beach_General();
		PixelShader = compile ps_2_0 PixelShader_Beach_General_Low();
	}
}

technique PTIShader
{
	pass p0
	{
		fvf = XYZ;

		LightEnable[0] = false;
		Lighting = False;

		ALPHABLENDENABLE = True;

		ColorOp[0] = Modulate;
		ColorArg1[0] = Texture;
		ColorArg2[0] = current;

		ColorOp[1] = Disable;
		AlphaOp[1] = Disable;

		VertexShader = compile vs_1_1 VertexShader_PTI();
		PixelShader = compile ps_2_0 PixelShader_PTI();
	}
}

technique TreeShader
{
	pass p0
	{
		ALPHABLENDENABLE = True;
		ALPHATESTENABLE = True;

		VertexShader = compile vs_1_1 VertexShader_TREE();
		PixelShader = compile ps_2_0 PixelShader_TREE();
	}
}