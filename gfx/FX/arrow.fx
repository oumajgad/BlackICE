texture tex0 < string name = "C:\\Active Projects\\eu3\\game\\gfx\\test\\testred.dds"; >;	// Base texture

float4x4 WorldViewProjectionMatrix;
float CurrentProgress;
// OpenHOI3 alone sets this one: above nought the filled part of the arrow ends anywhere between two cuts, softly, so that it
// can flow with the unit. At nought, as in the original, it is filled cut by cut.
float OpenhoiFill = 0.0;

sampler BaseTexture  =
sampler_state
{
    Texture = <tex0>;
	MinFilter = Anisotropic;
    MaxAnisotropy = 4;
    //MinFilter = Linear;//Point;
    MagFilter = Linear;//Point;
    MipFilter = None;//Linear;//Point;
    AddressU = Clamp;
    AddressV = Clamp;
	AddressW = Clamp;
};

struct VS_INPUT
{
    float4 vPosition  : POSITION;
    float2 vProgress  : TEXCOORD0;
	float2 vTexCoord  : TEXCOORD1;
};

struct VS_OUTPUT
{
    float4  vPosition : POSITION;
    float2  vTexCoord : TEXCOORD1;
	float  vProgress : TEXCOORD0;
};


VS_OUTPUT VertexShader_Arrow(const VS_INPUT v )
{
	VS_OUTPUT Out = (VS_OUTPUT)0;
   	Out.vPosition  = mul(v.vPosition, WorldViewProjectionMatrix );

	float progress = 1.0;
	if ( CurrentProgress < v.vProgress.x )
		progress = 0.0;
	if ( OpenhoiFill > 0 )
		progress = ( CurrentProgress - v.vProgress.x ) * OpenhoiFill;

	Out.vProgress  = progress;
	Out.vTexCoord = v.vTexCoord;

	return Out;
}

float4 PixelShader_Arrow( VS_OUTPUT v ) : COLOR
{
	// v.vTexCoord.x - is arrow?
	// v.vTexCoord.y - is position in y dir
	// v.vProgress - progress along arrow

	float2 Tex = float2(0, 0);
	Tex.x = v.vTexCoord.x;
	Tex.y = v.vTexCoord.y;// + (step(0.5, v.vProgress) * 0.5);
	if (v.vProgress > 0)
		Tex.y += 0.5;

	float4 OutColor = tex2D( BaseTexture, Tex );
	if ( OpenhoiFill > 0 )
		OutColor = lerp( tex2D( BaseTexture, v.vTexCoord ), tex2D( BaseTexture, v.vTexCoord + float2( 0, 0.5 ) ), saturate( v.vProgress ) );
//	float4 MrColor = float4(0,0,0,1);
//	if (Tex.x > 0.5)
//		MrColor.r = 1.0;
//	else
//		MrColor.b = 1.0;

	//OutColor = OutColor * OutColor.a + MrColor * float4(1.0-OutColor.a,1.0-OutColor.a,1.0-OutColor.a,1.0-OutColor.a);
	//OutColor.a = 1;
	return OutColor;
	//return float4(v.vProgress,0,0,1);//OutColor;
}


technique tec0
{
	pass p0
	{
		ALPHABLENDENABLE = True;
		ALPHATESTENABLE = True;
		//alphatest = true;
		//ColorOp[0] = Modulate;
		//ColorArg1[0] = Texture;
		//ColorArg2[0] = Current;

		//AlphaOp[0] = SelectArg1;
		//AlphaArg1[0] = Texture;
		//AlphaArg2[0] = Current;

		VertexShader = compile vs_2_0 VertexShader_Arrow();
		PixelShader = compile ps_2_0 PixelShader_Arrow();
	}
}