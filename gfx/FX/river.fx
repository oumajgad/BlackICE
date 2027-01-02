texture tex0 < string name = "River.tga"; >;
texture tex1 < string name = "RiverMovement.tga"; >;
texture tex2 < string name = "TerraIncog.dds"; >;		// Borders texture
texture tex3 < string name = "colormap_water.dds"; >;


#define X_OFFSET 0.5
#define Z_OFFSET 0.5

float4x4 WorldMatrix;
float4x4 ViewMatrix;
float4x4 ProjectionMatrix;
float4x4 AbsoluteWorldMatrix;
float	 vTime;

float	ColorMapHeight;
float	ColorMapWidth;

float	ColorMapTextureHeight;
float	ColorMapTextureWidth;

float	MapWidth;
float	MapHeight;

#ifdef OPENHOI3_MAP_COLOURS
// OpenHOI3's distance fields (BlackICE's map colours): red, how far a border between two countries is
texture OpenhoiBorderField < string ResourceName = "Base.tga"; >;
float OpenhoiFieldsFresh;
// The figures a map look may give otherwise, a theme's (OpenHOI3's effect_figures, interface/openhoi/maplook.txt)
float3 OpenhoiRiver = float3( 0.19, 0.30, 0.40 );
float OpenhoiRiverTone = 0.88;
float OpenhoiRiverFade = 0.0;	// how much the rivers go as the camera rises to the whole world, where a pale one breaks up into dots
sampler OpenhoiRiverField =
sampler_state
{
	Texture = <OpenhoiBorderField>;
	MinFilter = Linear;
	MagFilter = Linear;
	MipFilter = None;
	AddressU = Wrap;
	AddressV = Clamp;
};
#endif

sampler BaseTexture  =
sampler_state
{
    Texture = <tex0>;
    MinFilter = Linear;
    MagFilter = Linear;
    MipFilter = None;
    AddressU = clamp;
    AddressV = clamp;
};

sampler AnimatedTexture  =
sampler_state
{
    Texture = <tex1>;
    MinFilter = Linear;
    MagFilter = Linear;
    MipFilter = None;
    AddressU = Wrap;
    AddressV = Wrap;
};

sampler FOWTexture  =
sampler_state
{
    Texture = <tex2>;
    MinFilter = Linear;
    MagFilter = Linear;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;
};

sampler Water =
sampler_state
{
    Texture = <tex3>;
    MinFilter = Linear;
    MagFilter = Linear;
    MipFilter = None;
    AddressU = Clamp;
    AddressV = Clamp;
};



struct VS_INPUT
{
    float4 vPosition  : POSITION;
    float2 vTexCoord0 : TEXCOORD0;
    float2 vTexCoord1 : TEXCOORD1;
};

struct VS_OUTPUT
{
    float4  vPosition  : POSITION;
    float2  vTexCoord0 : TEXCOORD0;
    float2  vTexCoord1 : TEXCOORD1;
    float2  vTerrainTexCoord : TEXCOORD2;
    float2  vWaterTexCoord : TEXCOORD3;
#ifdef OPENHOI3_MAP_COLOURS
    float2  vOpenhoiWorld : TEXCOORD4;
#endif
};


VS_OUTPUT VertexShader_River(const VS_INPUT v )
{
	VS_OUTPUT Out = (VS_OUTPUT)0;
	float4x4 WorldView = mul(WorldMatrix, ViewMatrix);
	float3 P = mul(v.vPosition, (float4x3)WorldView);
	Out.vPosition  = mul(float4(P, 1), ProjectionMatrix);

	//Out.vPosition.z = Out.vPosition.z - 1.5f;

	Out.vTexCoord0 = v.vTexCoord0;
	Out.vTexCoord1 = v.vTexCoord1 - float2( 0, vTime* 0.3 );

	float4 WorldPosition = mul( v.vPosition, AbsoluteWorldMatrix );
	Out.vTerrainTexCoord  = float2( WorldPosition.x/2048.0f, WorldPosition.z/1024.0f );

	float WorldX = (ColorMapWidth * WorldPosition.x) / MapWidth;
	float WorldY = (ColorMapHeight * WorldPosition.z) / MapHeight;

	Out.vWaterTexCoord = float2( ( WorldX + X_OFFSET)/ColorMapTextureWidth, (WorldY + Z_OFFSET)/ColorMapTextureHeight );
#ifdef OPENHOI3_MAP_COLOURS
	Out.vOpenhoiWorld = WorldPosition.xz;
#endif

	return Out;
}

const float waterColorModValue = -0.3;

float4 PixelShader_River( VS_OUTPUT v ) : COLOR
{
	float4 OutColor = tex2D( BaseTexture, v.vTexCoord0.xy );

	float4 Movement = tex2D( AnimatedTexture, v.vTexCoord1 );

	float4 WaterColor = tex2D( Water, v.vWaterTexCoord );

	OutColor.rgb = (WaterColor.rgb+waterColorModValue) * Movement.a + OutColor.rgb * ( 1.0 - Movement.a );
	OutColor.rgb += Movement.rgb;
#ifdef OPENHOI3_MAP_COLOURS
	// the river the sea's water, not the pale blue of its picture: toned to a shallow sea, its shimmer kept as light
	float riverLum = dot( OutColor.rgb, float3( 0.3, 0.59, 0.11 ) );
	OutColor.rgb = lerp( OutColor.rgb, float3( OpenhoiRiver ) * ( 0.55 + 0.9 * riverLum ), OpenhoiRiverTone );
	if ( OpenhoiRiverFade > 0.0 )
	{
		float px = 0.5 * ( fwidth( v.vOpenhoiWorld.x ) + fwidth( v.vOpenhoiWorld.y ) );
		OutColor.a *= 1.0 - smoothstep( 0.9, 1.8, px ) * OpenhoiRiverFade;
	}
#endif

	return OutColor;
}

technique RiverShader
{
	pass p0
	{
		ALPHABLENDENABLE = true;
		ALPHATESTENABLE = true;

		VertexShader = compile vs_1_1 VertexShader_River();
		PixelShader = compile ps_2_0 PixelShader_River();
	}
}