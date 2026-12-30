// Direct3D 9 fixed-function path for RenderWare Im2D vertices.
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <d3d9.h>
#include <wrl/client.h>
#include <cstdint>
#include <vector>
#include <cstring>
#include <string>
#include <algorithm>
using Microsoft::WRL::ComPtr;
using u32=uint32_t;
using u8=uint8_t;
#define API extern "C" __declspec(dllexport)
static std::string err;
static bool fail(const char* label,HRESULT hr=E_INVALIDARG) {
    char text[164]; sprintf_s(text,"%s (0x%08lX)",label,hr);err=text;return false;
}
#define TRY(x) do { HRESULT hr_=(x);if(FAILED(hr_)) return fail(#x,hr_); }while(false)
struct Engine {
    HWND hwnd=nullptr;
    ComPtr<IDirect3D9> api;
    ComPtr<IDirect3DDevice9> dev;
    ComPtr<IDirect3DSurface9> target,copy,back,depth;
    std::vector<ComPtr<IDirect3DTexture9>> textures;
    ComPtr<IDirect3DVertexDeclaration9> decl,modelDecl;
    bool inModel=false;
    ComPtr<IDirect3DVertexBuffer9> vertex;
    ComPtr<IDirect3DIndexBuffer9> index;
    UINT width=0,height=0;
    bool started=false;
    UINT alphaRef=0;
    std::string adapter;
    ~Engine(){
        if(started)dev->EndScene();
        textures.clear();vertex.Reset();index.Reset();decl.Reset();modelDecl.Reset();target.Reset();copy.Reset();back.Reset();
        dev.Reset();api.Reset();
        if(hwnd)DestroyWindow(hwnd);
    }
    bool init(){
        api.Attach(Direct3DCreate9(D3D_SDK_VERSION));
        if(!api)return fail("Direct3DCreate9");
        hwnd=CreateWindowExW(0,L"STATIC",L"TextDraw Lab / D3D9",WS_POPUP,0,0,8,8,nullptr,nullptr,GetModuleHandle(nullptr),nullptr);
        if(!hwnd)return fail("CreateWindow");
        D3DPRESENT_PARAMETERS pp={};
        pp.Windowed=TRUE;pp.SwapEffect=D3DSWAPEFFECT_DISCARD;
        pp.hDeviceWindow=hwnd;pp.BackBufferWidth=8;pp.BackBufferHeight=8;
        pp.PresentationInterval=D3DPRESENT_INTERVAL_IMMEDIATE;
        D3DADAPTER_IDENTIFIER9 ai{};
        api->GetAdapterIdentifier(D3DADAPTER_DEFAULT,0,&ai);
        adapter=ai.Description;
        const DWORD flags=D3DCREATE_FPU_PRESERVE|D3DCREATE_MULTITHREADED;
        if(FAILED(api->CreateDevice(0,D3DDEVTYPE_HAL,hwnd,flags|D3DCREATE_HARDWARE_VERTEXPROCESSING,&pp,&dev))){
            TRY(api->CreateDevice(0,D3DDEVTYPE_HAL,hwnd,flags|D3DCREATE_SOFTWARE_VERTEXPROCESSING,&pp,&dev));
        }
        TRY(dev->GetRenderTarget(0,&back));
        const D3DVERTEXELEMENT9 layout[]={
            {0,0,D3DDECLTYPE_FLOAT4,D3DDECLMETHOD_DEFAULT,D3DDECLUSAGE_POSITIONT,0},
            {0,16,D3DDECLTYPE_D3DCOLOR,D3DDECLMETHOD_DEFAULT,D3DDECLUSAGE_COLOR,0},
            {0,20,D3DDECLTYPE_FLOAT2,D3DDECLMETHOD_DEFAULT,D3DDECLUSAGE_TEXCOORD,0},
            D3DDECL_END()
        };
        TRY(dev->CreateVertexDeclaration(layout,&decl));
        // xyz camera coordinates, padding to share the Im2D buffers.
        const D3DVERTEXELEMENT9 modelLayout[]={
            {0,0,D3DDECLTYPE_FLOAT3,D3DDECLMETHOD_DEFAULT,D3DDECLUSAGE_POSITION,0},
            {0,16,D3DDECLTYPE_D3DCOLOR,D3DDECLMETHOD_DEFAULT,D3DDECLUSAGE_COLOR,0},
            {0,20,D3DDECLTYPE_FLOAT2,D3DDECLMETHOD_DEFAULT,D3DDECLUSAGE_TEXCOORD,0},
            D3DDECL_END()
        };
        TRY(dev->CreateVertexDeclaration(modelLayout,&modelDecl));
        TRY(dev->CreateVertexBuffer(65536*28,D3DUSAGE_WRITEONLY|D3DUSAGE_DYNAMIC,0,D3DPOOL_DEFAULT,&vertex,nullptr));
        TRY(dev->CreateIndexBuffer(196608*2,D3DUSAGE_WRITEONLY|D3DUSAGE_DYNAMIC,D3DFMT_INDEX16,D3DPOOL_DEFAULT,&index,nullptr));
        textures.emplace_back();
        return true;
    }
    int upload(UINT w,UINT h,D3DFORMAT fmt,const u8* pixels,UINT size,UINT levels=1){
        if(!w||!h||w>8192||h>8192||!pixels)return fail("texture dimensions");
        bool dxt=(fmt==D3DFMT_DXT1||fmt==D3DFMT_DXT2||fmt==D3DFMT_DXT3||fmt==D3DFMT_DXT4||fmt==D3DFMT_DXT5);
        if(!levels||levels>14)return fail("TXD levels");
        ComPtr<IDirect3DTexture9> tex;
        TRY(dev->CreateTexture(w,h,levels,0,fmt,D3DPOOL_MANAGED,&tex,nullptr));
        for(UINT level=0;level<levels;level++){
            UINT rows=dxt?((h+3)/4):h;
            UINT cols=dxt?((w+3)/4)*(fmt==D3DFMT_DXT1?8:16):w*((fmt==D3DFMT_A8R8G8B8||fmt==D3DFMT_X8R8G8B8)?4:2);
            if(cols*rows>size)return fail("TXD mip size");
            D3DLOCKED_RECT lock={};
            TRY(tex->LockRect(level,&lock,nullptr,0));
            if(lock.Pitch<int(cols)){tex->UnlockRect(level);return fail("texture pitch");}
            for(UINT y=0;y<rows;y++)memcpy((u8*)lock.pBits+lock.Pitch*y,pixels+cols*y,cols);
            TRY(tex->UnlockRect(level));
            pixels+=cols*rows; size-=cols*rows;
            w=std::max(1u,w>>1); h=std::max(1u,h>>1);
        }
        if(size)return fail("TXD trailing bytes");
        for(size_t id=1;id<textures.size();++id){
            if(!textures[id]) {textures[id]=tex;return int(id);}
        }
        textures.push_back(tex);
        return (int)textures.size()-1;
    }
    bool begin(UINT w,UINT h,D3DCOLOR bg,UINT cull,UINT ref,bool transparent,UINT address) {
        inModel=false;
        if(started){dev->EndScene();started=false;}
        TRY(dev->SetDepthStencilSurface(nullptr));
        if(!target||w!=width||h!=height){
            TRY(dev->SetRenderTarget(0,back.Get()));
            target.Reset();copy.Reset();width=height=0;
            TRY(dev->CreateRenderTarget(w,h,D3DFMT_A8R8G8B8,D3DMULTISAMPLE_NONE,0,FALSE,&target,nullptr));
            TRY(dev->CreateOffscreenPlainSurface(w,h,D3DFMT_A8R8G8B8,D3DPOOL_SYSTEMMEM,&copy,nullptr));
            width=w;height=h;
        }
        TRY(dev->SetRenderTarget(0,target.Get()));
        TRY(dev->Clear(0,nullptr,D3DCLEAR_TARGET,bg,1.0f,0));
        TRY(dev->BeginScene());started=true;
        TRY(dev->SetVertexShader(nullptr));TRY(dev->SetPixelShader(nullptr));
        TRY(dev->SetVertexDeclaration(decl.Get()));
        TRY(dev->SetStreamSource(0,vertex.Get(),0,28));
        TRY(dev->SetIndices(index.Get()));
        TRY(dev->SetRenderState(D3DRS_CLIPPING,FALSE));
        TRY(dev->SetRenderState(D3DRS_SHADEMODE,D3DSHADE_FLAT));
        TRY(dev->SetRenderState(D3DRS_ZENABLE,FALSE));
        TRY(dev->SetRenderState(D3DRS_DITHERENABLE,TRUE));
        TRY(dev->SetRenderState(D3DRS_MULTISAMPLEANTIALIAS,TRUE));
        TRY(dev->SetRenderState(D3DRS_ZWRITEENABLE,FALSE));
        TRY(dev->SetRenderState(D3DRS_LIGHTING,FALSE));
        TRY(dev->SetRenderState(D3DRS_FOGENABLE,FALSE));
        TRY(dev->SetRenderState(D3DRS_CULLMODE,cull));
        alphaRef=ref;
        TRY(dev->SetRenderState(D3DRS_ALPHAREF,ref));
        TRY(dev->SetRenderState(D3DRS_ALPHAFUNC,D3DCMP_GREATER));
        TRY(dev->SetRenderState(D3DRS_SRCBLEND,D3DBLEND_SRCALPHA));
        TRY(dev->SetRenderState(D3DRS_DESTBLEND,D3DBLEND_INVSRCALPHA));
        TRY(dev->SetRenderState(D3DRS_SEPARATEALPHABLENDENABLE,transparent));
        if(transparent){
            TRY(dev->SetRenderState(D3DRS_SRCBLENDALPHA,D3DBLEND_ONE));
            TRY(dev->SetRenderState(D3DRS_DESTBLENDALPHA,D3DBLEND_INVSRCALPHA));
        }
        TRY(dev->SetTextureStageState(0,D3DTSS_COLORARG1,D3DTA_TEXTURE));
        TRY(dev->SetTextureStageState(0,D3DTSS_COLORARG2,D3DTA_DIFFUSE));
        TRY(dev->SetTextureStageState(0,D3DTSS_ALPHAARG1,D3DTA_TEXTURE));
        TRY(dev->SetTextureStageState(0,D3DTSS_ALPHAARG2,D3DTA_DIFFUSE));
        TRY(dev->SetSamplerState(0,D3DSAMP_ADDRESSU,address));
        TRY(dev->SetSamplerState(0,D3DSAMP_ADDRESSV,address));
        TRY(dev->SetSamplerState(0,D3DSAMP_MIPFILTER,D3DTEXF_NONE));
        return true;
    }
    bool beginModel() {
        if(width!=256||height!=256||!started)return fail("model target");
        if(!depth) {
            TRY(dev->CreateDepthStencilSurface(256,256,D3DFMT_D24X8,D3DMULTISAMPLE_NONE,0,TRUE,&depth,nullptr));
        }
        inModel=true;
        // The camera is at the origin, looking down +Z in the D3D coordinate system.
        // RenderWare uses a square view window of 0.5. Let the hardware clip polygons
        // in homogeneous space before the perspective divide, including near-plane UVs.
        D3DMATRIX identity={},projection={};
        identity._11=identity._22=identity._33=identity._44=1.0f;
        const float nearZ=0.01f,farZ=300.0f;
        projection._11=projection._22=2.0f;
        projection._33=farZ/(farZ-nearZ);
        projection._43=-nearZ*projection._33;
        projection._34=1.0f;
        TRY(dev->SetTransform(D3DTS_WORLD,&identity));
        TRY(dev->SetTransform(D3DTS_VIEW,&identity));
        TRY(dev->SetTransform(D3DTS_PROJECTION,&projection));
        TRY(dev->SetVertexDeclaration(modelDecl.Get()));
        TRY(dev->SetRenderState(D3DRS_CLIPPING,TRUE));
        TRY(dev->SetDepthStencilSurface(depth.Get()));
        TRY(dev->Clear(0,nullptr,D3DCLEAR_ZBUFFER,0,1.0f,0));
        TRY(dev->SetRenderState(D3DRS_ZENABLE,TRUE));
        TRY(dev->SetRenderState(D3DRS_ZWRITEENABLE,TRUE));
        TRY(dev->SetRenderState(D3DRS_ZFUNC,D3DCMP_LESSEQUAL));
        TRY(dev->SetRenderState(D3DRS_SHADEMODE,D3DSHADE_GOURAUD));
        return true;
    }
    bool draw(UINT tex,UINT kind,const void* v,UINT n,const unsigned short* i,UINT m,UINT blend,UINT filtering){
        if(!started||tex>=textures.size()||!v||n<3||kind<3||kind>5)return fail("draw args");
        if(m&&(!i||*std::max_element(i,i+m)>=n))return fail("invalid index");
        TRY(dev->SetRenderState(D3DRS_ALPHABLENDENABLE,blend!=0));
        TRY(dev->SetRenderState(D3DRS_ALPHATESTENABLE,blend!=0));
        if(inModel){
            const auto addrU=(filtering>>8)&15, addrV=(filtering>>12)&15;
            TRY(dev->SetSamplerState(0,D3DSAMP_ADDRESSU,addrU&&addrU<=4?addrU:1));
            TRY(dev->SetSamplerState(0,D3DSAMP_ADDRESSV,addrV&&addrV<=4?addrV:1));
            filtering&=255;
            const auto mip=(filtering>=5&&filtering<=7)?D3DTEXF_LINEAR:
                           (filtering==3||filtering==4)?D3DTEXF_POINT:D3DTEXF_NONE;
            TRY(dev->SetSamplerState(0,D3DSAMP_MIPFILTER,mip));
        }
        const auto filter=(filtering==1||(inModel&&(filtering==3||filtering==5)))?D3DTEXF_POINT:D3DTEXF_LINEAR;
        TRY(dev->SetSamplerState(0,D3DSAMP_MAGFILTER,filter));
        TRY(dev->SetSamplerState(0,D3DSAMP_MINFILTER,filter));
        TRY(dev->SetTexture(0,textures[tex].Get()));
        TRY(dev->SetTextureStageState(0,D3DTSS_COLOROP,tex?D3DTOP_MODULATE:D3DTOP_SELECTARG2));
        TRY(dev->SetTextureStageState(0,D3DTSS_ALPHAOP,tex?D3DTOP_MODULATE:D3DTOP_SELECTARG2));
        const auto type=D3DPRIMITIVETYPE(kind==3?D3DPT_TRIANGLELIST:kind==4?D3DPT_TRIANGLESTRIP:D3DPT_TRIANGLEFAN);
        UINT count=m?m:n;
        UINT faces=kind==3?count/3:count-2;
        if(n>65536||m>196608)return fail("batch size");
        void* data=nullptr;
        TRY(vertex->Lock(0,n*28,&data,D3DLOCK_DISCARD));
        memcpy(data,v,size_t(n)*28);
        TRY(vertex->Unlock());
        if(m){
            TRY(index->Lock(0,m*2,&data,D3DLOCK_DISCARD));
            memcpy(data,i,size_t(m)*2);
            TRY(index->Unlock());
            TRY(dev->DrawIndexedPrimitive(type,0,0,n,0,faces));
        }else{TRY(dev->DrawPrimitive(type,0,faces));}
        return true;
    }
    bool end(u8* output,size_t size){
        if(!started||!output||size!=size_t(width)*height*4)return fail("readback args");
        TRY(dev->EndScene());started=false;
        TRY(dev->GetRenderTargetData(target.Get(),copy.Get()));
        D3DLOCKED_RECT lock={};
        TRY(copy->LockRect(&lock,nullptr,D3DLOCK_READONLY));
        for(UINT y=0;y<height;y++)memcpy(output+size_t(width)*4*y,(u8*)lock.pBits+lock.Pitch*y,width*4);
        TRY(copy->UnlockRect());
        return true;
    }
};
API Engine* makeEngine(){auto d=new Engine();if(!d->init()){delete d;return nullptr;}return d;}
API const char* errorMessage(){return err.c_str();}
API const char* adapterName(Engine* d){return d->adapter.c_str();}
API int upload(Engine* d,UINT w,UINT h,UINT fmt,const u8* pixels,UINT size){return d->upload(w,h,D3DFORMAT(fmt),pixels,size);}
API int uploadMips(Engine* d,UINT w,UINT h,UINT fmt,const u8* pixels,UINT size,UINT levels){return d->upload(w,h,D3DFORMAT(fmt),pixels,size,levels);}
API int beginFrame(Engine* d,UINT w,UINT h,UINT bg,UINT c,UINT ref,UINT alpha,UINT address){return d->begin(w,h,bg,c,ref,alpha!=0,address);}
API int beginModel(Engine* d){return d->beginModel();}
API int drawBatch(Engine* d,UINT t,UINT k,const void* v,UINT n,const unsigned short* i,UINT m,UINT a,UINT f){return d->draw(t,k,v,n,i,m,a,f);}
API int endFrame(Engine* d,u8* out,size_t n){return d->end(out,n);}
API void releaseTexture(Engine* d,UINT id){if(id&&id<d->textures.size())d->textures[id].Reset();}
API void dispose(Engine* d){delete d;}
