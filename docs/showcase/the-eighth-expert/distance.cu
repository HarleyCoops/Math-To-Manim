#include <cuda_runtime.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#define CUDA(stmt) do{cudaError_t e=(stmt);if(e!=cudaSuccess){fprintf(stderr,"line %d %s\n",__LINE__,cudaGetErrorString(e));exit(1);}}while(0)
constexpr int L=40,N=256,H=4096,P=123,S=4608;
__global__ void gram_kernel(const float* W,double* G){
    int i=blockIdx.x%N,j=blockIdx.x/N%N,l=blockIdx.x/(N*N);
    auto w=W+l*N*(H+1);
    __shared__ double a[128];
    double sm=0.;
    for(int k=threadIdx.x;k<H;k+=blockDim.x) sm+=double(w[i*H+k])*w[j*H+k];
    a[threadIdx.x]=sm;__syncthreads();
    for(int step=64;step;step/=2){
        if(threadIdx.x<step)a[threadIdx.x]+=a[threadIdx.x+step];
        __syncthreads();
    }
    if(!threadIdx.x)G[blockIdx.x]=a[0];
}
__device__ double phi(double z){return sqrt(log1p(exp(z)));}
__device__ double deriv(double z){return 0.5/((1.+exp(-z))*phi(z));}
__global__ void solve(const double* gram,const float* states,const unsigned char* ids,double* result){
    int r=blockIdx.x;auto g=gram+(r%L)*N*N;auto b=states+r*S;
    __shared__ double slope[N],dist[N],d67,grad[N];
    __shared__ int active[6],rank[N],lost[N];
    int j=threadIdx.x;
    auto chosen=ids+((r/L)*43+(r%L)+3)*6;
    int rankj=0;

    // Rank equal scores in the engine's own order, then by ID.

    __shared__ int order[N];
    order[j]=6+j;
    for(int k=0;k<6;k++)if(chosen[k]==j)order[j]=k;
    __syncthreads();
    for(int i=0;i<N;i++) rankj+=b[i]>b[j]||(b[i]==b[j]&&order[i]<order[j]);
    rank[j]=rankj;slope[j]=deriv(double(b[N+j]));
    if(rankj<6)active[rankj]=j;
    __syncthreads();
    double best=1.e100,norm=0;int leaving=-1;
    if(rankj>=6)for(int k=0;k<6;k++){
        int i=active[k];double u=slope[i],v=slope[j];
        double gradlen=sqrt(u*u*g[N*i+i]+v*v*g[N*j+j]-2*u*v*g[N*i+j]);
        double d=gradlen>0?(double(b[i])-b[j])/gradlen:1.e100;
        if(k==5 && rankj==6)d67=d;
        if(d<best){best=d;leaving=i;norm=gradlen;}
    }
    dist[j]=best;lost[j]=leaving;grad[j]=norm;
    __syncthreads();
    if(j==0){
        int a=0;for(int t=1;t<N;t++)if(dist[t]<dist[a])a=t;
        int i=lost[a];auto o=result+r*9;
        o[0]=i;o[1]=a;o[2]=rank[i]+1;o[3]=rank[a]+1;o[4]=dist[a];o[5]=d67;
        o[6]=grad[a];o[7]=double(b[i])-b[a];o[8]=0;
        for(int t=0;t<N;t++)if(rank[t]==6)o[8]=double(b[active[5]])-b[t];
    }
}
template<typename T> T* read(const char*path,size_t n){
    FILE *f=fopen(path,"rb");std::vector<T> h(n);
    if(!f||fread(h.data(),sizeof(T),n,f)!=n||fgetc(f)!=EOF)exit(3);
    fclose(f);T *d;CUDA(cudaMalloc(&d,n*sizeof(T)));CUDA(cudaMemcpy(d,h.data(),n*sizeof(T),cudaMemcpyHostToDevice));return d;
}
int main(){
    auto w=read<float>("gate.f32",L*N*(H+1));
    auto x=read<float>("routes.f32",L*P*S);
    auto ids=read<unsigned char>("routes",P*43*6);
    double *g,*out;
    CUDA(cudaMalloc(&g,L*N*N*sizeof(double)));CUDA(cudaMalloc(&out,L*P*9*sizeof(double)));
    gram_kernel<<<L*N*N,128>>>(w,g);CUDA(cudaGetLastError());
    solve<<<P*L,N>>>(g,x,ids,out);CUDA(cudaGetLastError());CUDA(cudaDeviceSynchronize());
    std::vector<double> y(L*P*9);CUDA(cudaMemcpy(y.data(),out,y.size()*sizeof(double),cudaMemcpyDeviceToHost));
    FILE *f=fopen("tie.f64","wb");if(!f||fwrite(y.data(),sizeof(double),y.size(),f)!=y.size()||fclose(f))return 4;
    int c=0;for(int r=0;r<P*L;++r)c+=y[r*9+3]>7;
    printf("CUDA evaluated %d boundaries, challenger below seventh on %d decisions\n",P*L*6*(N-6),c);
}
