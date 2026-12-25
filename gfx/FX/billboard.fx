texture tex0 : Diffuse < string ResourceName = "Diffuse.tga"; >;

float vXOffset;
float vFlip;
float4x4 WorldMatrix;
float4x4 ViewProjectionMatrix;
float vMultiplier;
float vScale;
#ifdef OPENHOI3_MAP_COLOURS
// The map's small pictures printed (the share of it; 0 none), as a map look asks (OpenHOI3's effect_figures, interface/openhoi/maplook.txt): the grey of a photograph in one ink or the bare paper, a colour flat and dull.
float OpenhoiPictures = 0.0;
float3 OpenhoiPicturesInk = float3( 0.10, 0.10, 0.10 );
float3 OpenhoiPicturesPaper = float3( 0.88, 0.83, 0.70 );
float OpenhoiPicturesCut = 0.42;
#endif

sampler2D DiffuseTexture =
sampler_state
{
    texture = <tex0>;
    AddressU  = CLAMP;
    AddressV  = CLAMP;
    AddressW  = CLAMP;
    MIPFILTER = LINEAR;
    MINFILTER = LINEAR;
    MAGFILTER = LINEAR;
};

struct VS_INPUT
{
   float3 Position : POSITION;
   float2 TexCoord : TEXCOORD0;
};

struct VS_OUTPUT
{
   float4 Position :        POSITION;
   float2 TexCoord :        TEXCOORD0;
};

VS_OUTPUT Billboard_VS( VS_INPUT In )
{
	VS_OUTPUT Out = (VS_OUTPUT)0;
	float4x4 WorldViewProjectionMatrix = mul(WorldMatrix, ViewProjectionMatrix);
	Out.Position = mul( float4(In.Position.xyz * vScale, 1), WorldViewProjectionMatrix );
	Out.TexCoord = In.TexCoord;

	return Out;
}

float4 Billboard_PS( VS_OUTPUT In ) : COLOR
{
	float4 DiffuseColor = tex2D( DiffuseTexture, In.TexCoord + float2(vXOffset, 0.0) );
#ifdef OPENHOI3_MAP_COLOURS
	if ( OpenhoiPictures > 0.0 )
	{
		float high = max( DiffuseColor.r, max( DiffuseColor.g, DiffuseColor.b ) );
		float grey = dot( DiffuseColor.rgb, float3( 0.3, 0.59, 0.11 ) );
		float vivid = smoothstep( 0.28, 0.42, high - min( DiffuseColor.r, min( DiffuseColor.g, DiffuseColor.b ) ) );
		float3 plain = lerp( OpenhoiPicturesInk, OpenhoiPicturesPaper, smoothstep( OpenhoiPicturesCut - 0.05, OpenhoiPicturesCut + 0.05, grey ) );
		float3 dull = lerp( float3( grey, grey, grey ), DiffuseColor.rgb, 0.72 ) * OpenhoiPicturesPaper * 0.92;
		DiffuseColor.rgb = lerp( DiffuseColor.rgb, lerp( plain, dull, vivid ), OpenhoiPictures );
		DiffuseColor.a = lerp( DiffuseColor.a, smoothstep( 0.38, 0.62, DiffuseColor.a ), OpenhoiPictures );
	}
#endif
	return DiffuseColor * vMultiplier;
}

technique standard
{
	pass p0
	{
		ZENABLE = False;
		ZWRITEENABLE = False;
		ALPHABLENDENABLE = True;
		ALPHATESTENABLE = False;
	
		VertexShader = compile vs_2_0 Billboard_VS();
		PixelShader = compile ps_2_0 Billboard_PS();
	}
}