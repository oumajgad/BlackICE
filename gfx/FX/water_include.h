#ifndef WATER_INCLUDE_H
#define WATER_INCLUDE_H
texture NormalTex < string name = "sea_normal.dds"; >;
texture ColorTex < string name = "water.dds"; >;
texture OverlayTex < string name = "water.dds"; >;
texture FOWTex < string name = "Base.tga"; >;
texture color0 < string name = "Base.tga"; >;	// province color 0 
texture color1 < string name = "Base.tga"; >;	// province color 1
texture stripes < string name = "Base.tga"; >;	// color0 color1 mix
#ifdef OPENHOI3_MAP_COLOURS
texture OpenhoiBorderField < string ResourceName = "Base.tga"; >;	// OpenHOI3's distance fields: blue, to the coast
float4 OpenhoiSun;	// OpenHOI3's sun and globe, as the land's (terrain_2_0.fx)
float4 OpenhoiGlobe;
texture OpenhoiLight < string ResourceName = "Base.tga"; >;	// OpenHOI3's light on the land, where the map look has a lamp
float OpenhoiLightShare;
texture OpenhoiProvinceIds < string ResourceName = "Base.tga"; >;	// OpenHOI3's: which province each map pixel is, and the two colours of each by its number
texture OpenhoiProvinceColours < string ResourceName = "Base.tga"; >;
texture OpenhoiProvinceSecondColours < string ResourceName = "Base.tga"; >;
// The figures a map look may give otherwise, a theme's (OpenHOI3's effect_figures, interface/openhoi/maplook.txt)
float3 OpenhoiSeaDeep = float3( 0.03, 0.055, 0.095 );
float3 OpenhoiSeaShallow = float3( 0.16, 0.25, 0.34 );
float3 OpenhoiShelf = float3( 0.30, 0.45, 0.53 );
float OpenhoiShelfWidth = 10.0;
float OpenhoiShelfStrength = 0.6;
float OpenhoiShelfCurve = 1.4;
float OpenhoiFoam = 0.08;
float3 OpenhoiFoamColour = float3( 1.0, 1.0, 1.0 );
float OpenhoiWaveLight = 0.14;
float OpenhoiGlint = 0.35;
float3 OpenhoiNightTone = float3( 0.64, 0.68, 0.80 );
float OpenhoiChart = 0.0;
float3 OpenhoiChartColour = float3( 0.30, 0.28, 0.23 );
float OpenhoiChartFrom = 1.2;
float OpenhoiChartTo = 2.6;
float OpenhoiShelfDusk = 1.0;
float OpenhoiBoard = 0.0;	// a situation board, as the land's (terrain_2_0.fx): a map mode's grey leaves the sea dark
// The sea printed (the share of it; 0 none): one flat ink, a hard line of the paper along the coasts (as wide as OpenhoiShelfWidth says, never under two of the screen's), and on it, thinner and
// thinner, the lines an engraver rules round a coast; the night sprayed on.
float OpenhoiFlat = 0.0;
float OpenhoiSeaLines = 0.5;
float OpenhoiSeaSoft = 0.0;	// of a printed sea (OpenhoiFlat): 0 the ruled coast above, 1 no line at all, the shelf laid on with a spray gun, one tint into the other
float OpenhoiSeaGrain = 0.0;	// and how far that spray is seen as grains of the one tint or of the other
float OpenhoiSeaPrint = 0.0;	// a map mode's colours on the sea: 0 all of them, 1 only those that are a colour - a grey or a black leaves the sea as it is
#endif


sampler WorldColor  =
sampler_state
{
    Texture = <ColorTex>;
    MinFilter = Linear;
    MagFilter = Linear;
    MipFilter = None;
    AddressU = Wrap;
    AddressV = Wrap;
};

sampler Overlay  =
sampler_state
{
    Texture = <OverlayTex>;
    MinFilter = Linear; //Point;
    MagFilter = Point;
    MipFilter = Linear;
    AddressU = Wrap;
    AddressV = Wrap;
};

///

sampler WaterNormalMap  =
sampler_state
{
    Texture = <NormalTex>;
    MinFilter = Linear; //Point;
    MagFilter = Linear;
    MipFilter = Linear;
    AddressU = Wrap;
    AddressV = Wrap;
//    AddressW = Wrap;
};

sampler FOWTexture  =
sampler_state
{
    Texture = <FOWTex>;
    MinFilter = Linear;
    MagFilter = Linear;
    MipFilter = None;
    AddressU = Wrap;
    AddressV = Wrap;
};

sampler ColorTexture0  =
sampler_state
{
    Texture = <color0>;
    MinFilter = Linear;
    MagFilter = Linear;
    MipFilter = None;
    AddressU = Wrap;
    AddressV = Wrap;
};
sampler ColorTexture1  =
sampler_state
{
    Texture = <color1>;
    MinFilter = Linear;
    MagFilter = Linear;
    MipFilter = None;
    AddressU = Wrap;
    AddressV = Wrap;
};
sampler StripesTexture  =
sampler_state
{
	Texture = <stripes>;
	MinFilter = Linear;
	MagFilter = Linear;
	MipFilter = None;
	AddressU = Wrap;
	AddressV = Wrap;
};

#ifdef OPENHOI3_MAP_COLOURS
sampler OpenhoiCoast  =
sampler_state
{
	Texture = <OpenhoiBorderField>;
	MinFilter = Linear;
	MagFilter = Linear;
	MipFilter = None;
	AddressU = Wrap;
	AddressV = Clamp;
};
sampler OpenhoiLightMap  =
sampler_state
{
	Texture = <OpenhoiLight>;
	MinFilter = Linear;
	MagFilter = Linear;
	MipFilter = None;
	AddressU = Wrap;
	AddressV = Clamp;
};
sampler OpenhoiSeaIds  =
sampler_state
{
	Texture = <OpenhoiProvinceIds>;
	MinFilter = Point;
	MagFilter = Point;
	MipFilter = None;
	AddressU = Wrap;
	AddressV = Clamp;
};
sampler OpenhoiSeaColours  =
sampler_state
{
	Texture = <OpenhoiProvinceColours>;
	MinFilter = Point;
	MagFilter = Point;
	MipFilter = None;
	AddressU = Clamp;
	AddressV = Clamp;
};
sampler OpenhoiSeaSecondColours  =
sampler_state
{
	Texture = <OpenhoiProvinceSecondColours>;
	MinFilter = Point;
	MagFilter = Point;
	MipFilter = None;
	AddressU = Clamp;
	AddressV = Clamp;
};

// Where a map pixel's province has its colours in the two; and the pixel's colour, the stripes' share of the second in it.
float2 OpenhoiSeaPlace( float2 cell )
{
	float2 id = tex2D( OpenhoiSeaIds, ( cell + 0.5 ) / float2( 5616.0, 2160.0 ) ).rg;
	return ( floor( id * 255.0 + 0.5 ) + 0.5 ) / 256.0;
}
float4 OpenhoiSeaColourAt( float2 cell, float second )
{
	float2 at = OpenhoiSeaPlace( cell );
	return lerp( tex2D( OpenhoiSeaColours, at ), tex2D( OpenhoiSeaSecondColours, at ), second );
}
#endif

////////////////////////////////////////////////////////////////////////////////////////////////////////////


float Fresnel(float NdotL, float fresnelBias, float fresnelPow)

{
  float facing = (1.0 - NdotL);
  return max(fresnelBias +
             (1.0 - fresnelBias) * pow(facing, fresnelPow), 0.0);
}

const float WRAP = 0.8;
const float WaveModOne = 3.0;
const float WaveModTwo =  8.0;

const float SpecValueOne = 20.0;
const float SpecValueTwo =  5.0;

const float vWaterTransparens = 1.0f;//0.6; //more transparance lets you see more of background
const float vColorMapFactor = 2.5f; //how much colormap

#endif

#ifdef SIMPLE

#ifdef PROVINCE_COLOR
float4 PixelShader_WaterSimpleColor( VS_OUTPUT_WATER IN ) : COLOR
#else
float4 PixelShader_WaterSimple( VS_OUTPUT_WATER IN ) : COLOR
#endif
{
	float4 OutColor = float4( 0.3, 0.4, 0.5, 1 );
	

#ifdef PROVINCE_COLOR
	float4 ProvinceColor  = tex2D( ColorTexture0, IN.WorldTexture );
	OutColor = lerp( OutColor, ProvinceColor, 1.0f );
#endif

	float FOW  = saturate( tex2D( FOWTexture, IN.WorldTexture  ).b + 1.0 );
	OutColor.rgb *= FOW;
	return OutColor;
}

#else // SIMPLE

#ifdef FAR
#ifdef PROVINCE_COLOR
float4 PixelShader_WaterFarColor( VS_OUTPUT_WATER IN ) : COLOR
#else // PROVINCE_COLOR
float4 PixelShader_WaterFar( VS_OUTPUT_WATER IN ) : COLOR
#endif // PROVINCE_COLOR
#else // FAR
#ifdef PROVINCE_COLOR
float4 PixelShader_WaterColor( VS_OUTPUT_WATER IN ) : COLOR
#else // PROVINCE_COLOR
float4 PixelShader_Water( VS_OUTPUT_WATER IN ) : COLOR
#endif // PROVINCE_COLOR
#endif // FAR
{
	float3 WorldColorColor = tex2D( WorldColor, IN.vUV ).rgb;

#ifndef FAR

	/* Removed waves - Dozed

	float2 UV = IN.WorldTexture * 256;
	float2 coordA = UV * 3;
	coordA.xy += 0.1;
	float2 coordB = UV;
	coordB.y += 0.1;
	float2 coordC = UV * 2;
	coordC.y += 0.15;
	float2 coordD = UV * 5;
	coordD.y += 0.3;	
		
	float3 vBumpA = tex2D( WaterNormalMap, coordA.xy ).rgb;
	coordB.x -= 0.03 * Time;
	coordB.y += 0.05 * Time;	
	float3 vBumpB = tex2D( WaterNormalMap, coordB.xy ).rgb;
	coordC.x += 0.02 * Time;
	coordC.y -= 0.07 * Time;
	float3 vBumpC = tex2D( WaterNormalMap, coordC.xy ).rgb;
	coordD.x += 0.06 * Time;
	coordD.y -= 0.02 * Time;
	float3 vBumpD = tex2D( WaterNormalMap, coordD.xy + 0.01 * Time ).rgb;

	float3 vBumpTex = normalize(WaveModOne * (vBumpA.xyz + vBumpB.xyz +
                                 vBumpC.xyz + vBumpD.xyz) - WaveModTwo);

	                                         	
	float3 eyeDir = normalize( float3( 0.0, 1.0, 1.0 ) ); 
	float NdotL = max(dot(eyeDir, (vBumpTex/2)), 0);
	
	NdotL = saturate((NdotL + WRAP) / (1 + WRAP));
	
	float3 color = NdotL * WorldColorColor; // * vColorMapFactor);
	
	//return float4( color, 1 );
	float3	reflVector = -reflect( float3( 0.0, 0.5, 1.0 ), vBumpTex );
	float	specular = dot( normalize( reflVector), eyeDir );	 
	specular = saturate( specular );
	
	specular = pow( specular, SpecValueOne );
	color += (specular/SpecValueTwo);

	*/

	//Smooth lighter coastline with better ocean color - Dozed

	//Grayscale of expected color
	float gray = (WorldColorColor.r + WorldColorColor.g + WorldColorColor.b) / 3;
	gray = pow(gray, 1.05);

	//New Color
	float3 light = float3(68/255.0, 87/255.0, 107/255.0);

	//Combine
	float3 color = light * gray;
#ifdef OPENHOI3_MAP_COLOURS
	// OpenHOI3's map colours (BlackICE): the colour map's light drawn as the sea's depth
	float shallow = saturate( ( gray - 0.5 ) / 0.45 );
	color = lerp( float3( OpenhoiSeaDeep ), float3( OpenhoiSeaShallow ), pow( shallow, 1.2 ) );
	// and the shelf along the coast, by how far the shore is, with a faint light line at it
	float coastS = tex2D( OpenhoiCoast, IN.WorldTexture ).b * 2.0 - 1.0;
	// how far out from the coast as the land draws it - given up where it runs past the smoothed line by coast_cut
	float shore = max( 0.0 - sign( coastS ) * coastS * coastS * 48.0, 0.0 );
	float px = max( fwidth( shore ), 0.0001 );
	float shelf = pow( 1.0 - saturate( shore / max( OpenhoiShelfWidth, 6.0 * px ) ), OpenhoiShelfCurve );
	if ( OpenhoiShelfDusk < 1.0 )
	{
		// weaker where the coast lies out of the lamp's light
		float2 lit = tex2D( OpenhoiLightMap, IN.WorldTexture ).rg;
		shelf *= lerp( OpenhoiShelfDusk, 1.0, lerp( lit.x, lit.y, OpenhoiLightShare ) );
	}
	color = lerp( color, float3( OpenhoiShelf ), shelf * OpenhoiShelfStrength );
	if ( OpenhoiFlat > 0.0 )
	{
		float edge = max( OpenhoiShelfWidth, 2.0 * px );
		float rule = 0.55 * px;
		float gap = max( 2.2, 6.0 * px );
		float near1 = 1.0 - smoothstep( rule, rule + px, abs( shore - edge - gap ) );
		float near2 = 1.0 - smoothstep( rule, rule + px, abs( shore - edge - 2.3 * gap ) );
		float near3 = 1.0 - smoothstep( rule, rule + px, abs( shore - edge - 4.0 * gap ) );
		float lines = max( near1, max( near2 * 0.62, near3 * 0.36 ) ) * OpenhoiSeaLines;
		float line0 = 1.0 - smoothstep( edge - 0.5 * px, edge + 0.5 * px, shore );
		float3 printed = lerp( float3( OpenhoiSeaDeep ), float3( OpenhoiShelf ), max( line0, lines ) );
		float2 worldS = IN.WorldTexture * float2( 5616.0, 2160.0 );
		float cellS = exp2( floor( log2( max( 0.5 * ( fwidth( worldS.x ) + fwidth( worldS.y ) ), 0.0001 ) ) + 0.5 ) );
		float2 atS = floor( worldS / cellS );
		float grainS = frac( sin( dot( atS, float2( 39.346, 11.135 ) ) ) * 43758.5453 );
		float sprayed = shelf * OpenhoiShelfStrength;
		sprayed = lerp( sprayed, step( grainS, sprayed ), OpenhoiSeaGrain );
		float3 soft = lerp( lerp( float3( OpenhoiSeaDeep ), float3( OpenhoiSeaShallow ), pow( shallow, 1.2 ) ), float3( OpenhoiShelf ), sprayed );
		printed = lerp( printed, soft * ( 1.0 + ( grainS - 0.5 ) * 0.5 * OpenhoiSeaGrain ), OpenhoiSeaSoft );
		color = lerp( color, printed, OpenhoiFlat );
	}
	// the shore's foam rising and falling, as waves lap at it
	float lap = 0.55 + 0.45 * sin( shore * 1.7 - Time * 1.3 );
	color += ( 1.0 - smoothstep( 0.0, max( 1.2 * px, 0.5 ), shore ) ) * OpenhoiFoam * ( 0.6 + 0.8 * lap ) * OpenhoiFoamColour;
	if ( OpenhoiChart > 0.0 )
	{
		// from far off the sea is the paper of a staff chart, its grid and folds the original's far picture
		float far = OpenhoiChart * smoothstep( OpenhoiChartFrom, OpenhoiChartTo, 2160.0 * fwidth( IN.WorldTexture.y ) );
		// laid as the original's far sea lays it: darker where the picture is dark, lighter where it is light
		float3 paper = tex2D( Overlay, IN.WorldPos / 512.0f ).rgb;
		float3 base = float3( OpenhoiChartColour ) * ( 0.85 + 0.3 * shallow );
		float3 dark = step( paper, float3( 0.5, 0.5, 0.5 ) );
		float3 chart = dark * ( 2.0 * paper * base ) + ( 1.0 - dark ) * ( 1.0 - 2.0 * ( 1.0 - paper ) * ( 1.0 - base ) );
		color = lerp( color, chart, far );
	}
	// and the night, as on the land
	float2 uvN = IN.WorldTexture;
	float lonN = ( uvN.x - OpenhoiGlobe.x ) / OpenhoiGlobe.z;
	float latN = clamp( ( uvN.y - OpenhoiGlobe.y ) / OpenhoiGlobe.w, -89.0, 89.0 );
	float eN = sin( latN * 0.0174533 ) * sin( OpenhoiSun.y * 0.0174533 )
		+ cos( latN * 0.0174533 ) * cos( OpenhoiSun.y * 0.0174533 ) * cos( ( lonN - OpenhoiSun.x ) * 0.0174533 );
	float nightW = smoothstep( 0.10, -0.12, eN ) * OpenhoiSun.z;
	if ( OpenhoiFlat > 0.0 )
	{
		float2 worldN = IN.WorldTexture * float2( 5616.0, 2160.0 );
		float cellN = exp2( floor( log2( max( 0.5 * ( fwidth( worldN.x ) + fwidth( worldN.y ) ), 0.0001 ) ) + 0.5 ) );
		nightW = lerp( nightW, step( frac( sin( dot( floor( worldN / cellN ), float2( 39.346, 11.135 ) ) ) * 43758.5453 ), nightW ), OpenhoiFlat );
	}
	// the sea moving: its normal map in two layers drifting apart, lighting the swell, and the sun glinting off it by day
	float2 uvW = IN.WorldTexture * 200.0;
	float3 nA = tex2D( WaterNormalMap, uvW + float2( 1.0, 0.4 ) * Time * 0.012 ).rgb * 2.0 - 1.0;
	float3 nB = tex2D( WaterNormalMap, uvW * 1.7 - float2( 0.5, 1.0 ) * Time * 0.012 * 1.3 ).rgb * 2.0 - 1.0;
	float3 nW = normalize( nA + nB + float3( 0.0, 0.0, 1.0 ) );
	float swell = dot( nW, normalize( float3( -0.45, 0.35, 0.82 ) ) );
	color *= 1.0 - OpenhoiWaveLight + OpenhoiWaveLight * 2.0 * saturate( swell );
	color += pow( saturate( swell ), 28.0 ) * OpenhoiGlint * ( 1.0 - nightW );
	color = lerp( color, color * float3( OpenhoiNightTone ), nightW );
#endif

#else

	//float3 color = WorldColorColor* 0.8;

	//Smooth lighter coastline with better ocean color - Dozed

	//Grayscale of expected color
	float gray = (WorldColorColor.r + WorldColorColor.g + WorldColorColor.b) / 3;
	gray = pow(gray, 1.05);

	//New Color
	float3 light = float3(66/255.0, 79/255.0, 94/255.0);

	//Combine
	float3 color = light * gray;

#endif
	
	float2 WorldTexUV = IN.WorldTexture;
	WorldTexUV += 0.5 / float2( FOW_SIZE_X, FOW_SIZE_Y );

	float xoffset = 0.5 / FOW_SIZE_X;
	float yoffset = 0.5 / FOW_SIZE_Y;

#ifdef PROVINCE_COLOR
	float4 ProvinceColor  = tex2D( ColorTexture0, WorldTexUV + float2( -xoffset, yoffset) );
	ProvinceColor  += tex2D( ColorTexture0, WorldTexUV + float2( xoffset, yoffset) );
	ProvinceColor  += tex2D( ColorTexture0, WorldTexUV + float2( -xoffset, -yoffset) );
	ProvinceColor  += tex2D( ColorTexture0, WorldTexUV + float2( xoffset, -yoffset) );
	ProvinceColor /= 4;

	float4 ProvinceColor1  = tex2D( ColorTexture1, WorldTexUV + float2( -xoffset, yoffset) );
	ProvinceColor1  += tex2D( ColorTexture1, WorldTexUV + float2( xoffset, yoffset) );
	ProvinceColor1  += tex2D( ColorTexture1, WorldTexUV + float2( -xoffset, -yoffset) );
	ProvinceColor1  += tex2D( ColorTexture1, WorldTexUV + float2( xoffset, -yoffset) );
	ProvinceColor1 /= 4;

	float2 TerrainCoord = IN.WorldPos;
	TerrainCoord += 0.5;
	TerrainCoord /= 8.0;
	float vColor = tex2D( StripesTexture, TerrainCoord ).a;
	ProvinceColor = lerp( ProvinceColor, ProvinceColor1, vColor );
#ifdef OPENHOI3_MAP_COLOURS
	// The two rasters above have 1024 texels for the map's 5616 pixels across: a colour that ends between two sea zones ends in smeared
	// stripes there. By the provinces' own numbers it ends where the zone does, over about a pixel of the screen.
	float2 cellP = IN.WorldTexture * float2( 5616.0, 2160.0 ) - 0.5;
	float2 cellC = floor( cellP );
	float2 cellF = cellP - cellC;
	float cellW = clamp( 1.5 * fwidth( IN.WorldTexture.y ) * 2160.0, 0.35, 1.0 );
	cellF = saturate( ( cellF - 0.5 ) / cellW + 0.5 );
	float2 cellId = OpenhoiSeaPlace( cellC );
	float4 near = lerp( lerp( OpenhoiSeaColourAt( cellC, vColor ), OpenhoiSeaColourAt( cellC + float2( 1, 0 ), vColor ), cellF.x ),
		lerp( OpenhoiSeaColourAt( cellC + float2( 0, 1 ), vColor ), OpenhoiSeaColourAt( cellC + float2( 1, 1 ), vColor ), cellF.x ), cellF.y );
	// Until the map of the numbers is made, a second after the map is first drawn, every number is nought.
	ProvinceColor = lerp( ProvinceColor, near, step( 0.0025, cellId.x + cellId.y - 1.0 / 256.0 ) );
	if ( OpenhoiBoard > 0.0 )
	{
		// on a situation board a zone of which the mode says nothing, grey, stays the dark sea
		float said = saturate( ( max( ProvinceColor.r, max( ProvinceColor.g, ProvinceColor.b ) ) - min( ProvinceColor.r, min( ProvinceColor.g, ProvinceColor.b ) ) ) * 6.0 - 0.15 );
		ProvinceColor.rgb = lerp( color, ProvinceColor.rgb, 0.08 + 0.92 * said );
	}
#endif
#ifdef OPENHOI3_MAP_COLOURS
	float seaHigh = max( ProvinceColor.r, max( ProvinceColor.g, ProvinceColor.b ) );
	float seaInked = smoothstep( 0.05, 0.20, seaHigh - min( ProvinceColor.r, min( ProvinceColor.g, ProvinceColor.b ) ) );
	color = lerp( color, ProvinceColor, 0.8f * lerp( 1.0, seaInked, OpenhoiSeaPrint ) );
#else
	color = lerp( color, ProvinceColor, 0.8f );
#endif
	float4 OutColor = float4( color, vWaterTransparens );
	float FOW = 1;
#else
	
	float FOW  = tex2D( FOWTexture, WorldTexUV + float2( -xoffset, yoffset) ).b;
	FOW  += tex2D( FOWTexture, WorldTexUV + float2( xoffset, yoffset) ).b;
	FOW  += tex2D( FOWTexture, WorldTexUV + float2( -xoffset, -yoffset) ).b;
	FOW  += tex2D( FOWTexture, WorldTexUV + float2( xoffset, -yoffset) ).b;
	FOW /= 4;

	//return float4(FOW.rrr, 1.0);
	//FOW = saturate ( FOW * 2 - 1 );
	//FOW = saturate ( FOW + 0.5 );
	
	//Removed FOW - Dozed
	float4 OutColor = float4( color /* * FOW */, vWaterTransparens);
	//OutColor.rgb = float3(0,0,0);

#endif // PROVINCE_COLOR

#ifdef FAR
	float4 overlay = tex2D( Overlay, IN.WorldPos / 512.0f );
	float3 overlay_mask = overlay < .5;
	
	OutColor.rgb = overlay_mask * (2 * overlay.rgb * OutColor.rgb) + ( 1.0f - overlay_mask )*(1 - 2 * (1 - overlay.rgb) * (1 - OutColor.rgb));
	OutColor.rgb *= step(0.01f, FOW );
	//OutColor.a = OutColor.a * overlay.a;
#endif
	return OutColor;
}

#endif // SIMPLE

#undef SIMPLE
#undef PROVINCE_COLOR
#undef FAR