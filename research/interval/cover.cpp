// Exact affine interval cover, C++17. No libraries beyond the standard library.
// Run via verify.py. All affine functions are of eight nonnegative tail gaps.
// We return failure for survivors, arithmetic errors and resource bounds.
#include <algorithm>
#include <array>
#include <cstring>
#include <cstdlib>
#include <iostream>
#include <vector>
using namespace std;
using I=long long;
const int N=8;
// f(x) = a[N] + sum_i a[i]*x[i].
struct F{
    I a[N+1];
    F()=default;
    F(I x):a{} {a[N]=x;}
    I& operator[](int i){return a[i];}
    F operator+(F b)const{for(int i=0;i<=N;i++)b[i]+=a[i];return b;}
    F operator-(F b)const{for(int i=0;i<=N;i++)b[i]=a[i]-b[i];return b;}
    F operator*(I x)const{F b;for(int i=0;i<=N;i++)b[i]=a[i]*x;return b;}
};
long long pivots=0,pairs=0;
// Feasibility dictionary. Each row is a nonnegative variable expressed
// in terms of the N current nonbasic variables, over common denominator d.
// The first N rows track original coordinates, and never leave that role.
// Add f >= 0. A negative constant with no positive coefficient proves
// infeasibility. All other basis changes are checked exact substitutions.
struct LP{
    int n=N,idx[420],col[N];I d=1; F rows[420];
    LP(){for(int j=0;j<N;j++)idx[j]=col[j]=j,rows[j]=F(0),rows[j][j]=1;}
    LP(const LP& b):n(b.n),d(b.d){memcpy(col,b.col,sizeof col);memcpy(idx,b.idx,sizeof(int)*n);memcpy(rows,b.rows,sizeof(F)*n);}
    F eval(F f)const{
        for(I v:f.a)if(v< -1000000||v>1000000)abort();
        F h(f.a[N]*d);
        for(int i=0;i<N;i++)if(f[i])h=h+rows[i]*f[i];return h;
    }
    bool possible(F f)const{auto h=eval(f);return *max_element(h.a,h.a+N)>0||h[N]>=0;}
    bool add(F f){
        F h=eval(f);for(I x:h.a)if(x>1000000000||x< -1000000000)abort();
        if(h[N]>=0&&*min_element(h.a,h.a+N)>=0)return true;
        if(n>=420)abort();rows[n]=h;idx[n]=n;n++;
        int iter=0;
        while(true){
            int i=-1,j=-1;
            for(int k=N;k<n;k++)if(rows[k][N]<0&&(i<0||idx[k]<idx[i]))i=k;
            if(i==-1)return true;
            F z=rows[i];
            for(int k=0;k<N;k++)if(z[k]>0&&(j<0||col[k]<col[j]))j=k;
            if(j==-1)return false;
            if(++iter>10000)abort();pivots++;
            I p=z[j];z[j]=-d;
            for(int k=0;k<n;k++)if(k!=i){
                I b=rows[k][j];rows[k][j]=0;
                if(b==0&&p==d)continue;
                for(int l=0;l<=N;l++){I v=rows[k][l]*p-b*z[l];I t=v/d;if(t*d!=v||t>1000000000||t< -1000000000)abort();rows[k][l]=t;}
            }
            rows[i]=z*(-1);d=p;swap(idx[i],col[j]);
        }
    }
};
// A segment denotes integers strictly above l and at most r. len is a capacity.
struct Seg{F l,r; int len,id;};
struct Side{int S;Seg t[11];vector<F> pts;} sides[2];
int m,holes,R[2],E[2];
F a[2][4];
// Order 0..8: lambda plus each negative tail, the double core,
// then lambda plus each positive tail. Order 9,10: beta then alpha.
void build(int h,int r,int s){
    Side &b=sides[h];b.S=r*(r+1)/2;b.pts.clear();
    F p=a[h][0],q=a[h][1],c=a[h][2],L=a[h][3],l=L-c-p-q,alpha=c-p-q,beta=alpha-L+c;
    F y[8];for(int i=0;i<4;i++)y[i]=F()-a[1-h][3-i],y[4+i]=a[h][i];
    for(int i=0;i<11;i++){
        F x=(i==10?alpha:i==9?beta:i==4?l:l+y[i-(i>4)]);
        int f=i==4?2:1;
        b.t[i]={x-s*f-1,x+r*f,f*(r+s)+1-(i==4?0:holes),i};}
    for(int i=0;i<8;i++)for(int j=i;j<8;j++)b.pts.push_back(l+y[i]+y[j]);
    for(int i=0;i<7;i++)for(F f:{alpha,beta})b.pts.push_back(f+y[i]);
    for(F f:{q*2+c+L,q*3+L,c*2+q*2,q*3+c,q*4})b.pts.push_back(f-L-c-q-p);
}
struct Gap{F u,v; int h,id;};
using Gaps=vector<Gap>;
long long depthct[3],tried[3],refines=0;
int lim=55;
// Count possible isolated labels in each gap in a larger rational domain.
// The pass limit affects speed only. No survivor is certified as impossible.
bool refine(LP& p,const Gaps& gaps){
    for(int pass=0;pass<4;pass++){
        long long old=pivots;
        for(auto g:gaps){
            F width=g.v-g.u;
            if(!p.possible(width-1))continue;
            int n=0;
            for(auto t:sides[g.h].pts){
                if(!p.possible(t-g.u-1)||!p.possible(g.v-t))continue;
                LP q(p); if(q.add(width-1)&&q.add(t-g.u-1)&&q.add(g.v-t))n++;
            }
            if(!p.add(F(n)-width))return false;
        }
        if(pivots==old&&pass>=1)break;
    }
    return true;
}

// Can x be missing on this side? Test each copy of that hole in
// each selected one-core interval. The other intervals can be enlarged.
bool test(LP&,const Gaps&,int,int,int);
bool hole_at(LP& p,const Gaps& gaps,int side,int x,int level){
    if(level>40)abort();
    for(int k=0;k<(side==2?2:1);k++){
        int side0=side==2?k:side;
        int x0=side==2?(k?x%100:x/100):x;
        for(auto g:gaps){
            int h=g.h;
            if(g.id<0||(g.id==4&&x0!=R[side0]-1))continue;
            auto& s=sides[h];int f=1+(g.id==4);
            F v=s.t[g.id].r-R[h]*f+(h==side0?1:-1)*(x0+(f-1)*R[side0]);
            I y=p.eval(v)[N];
            if(y<=0||y>=(s.S+1)*p.d)continue;
            bool hit=false;
            for(auto e:s.t)if(e.id!=g.id&&p.eval(e.l+1)[N]<=y&&y<=p.eval(e.r)[N]){hit=true;break;}
            if(hit)continue;
            for(auto t:s.pts)if(p.eval(t)[N]==y){hit=true;break;}
            if(hit)continue;
            // Disjunction: outside the compulsory window, or covered by another term.
            auto sub=[&](F l,F r){
                if(!p.possible(l)||!p.possible(r))return false;
                LP q(p);return q.add(l)&&q.add(r)&&test(q,gaps,level+1,side,x);
            };
            if(sub(F()-v,0)||sub(v-s.S-1,0))return true;
            for(auto e:s.t)if(e.id!=g.id&&sub(v-e.l-1,e.r-v))return true;
            for(auto t:s.pts)if(sub(v-t,t-v))return true;
            return false;
        }
    }
    return true;
}
// An actual missing coordinate must work in every selected translate.
// If both sides have one hole, also require a common placement of the tails.
// Encode the two magnitudes as 100*x+y, each strictly below 100.
bool valid(LP& p,const Gaps& gaps){
    vector<int> options[2];
    for(int side=0;side<2;side++)if(E[side]){
        for(int x=R[side]-1;x>0;x--){
            if(hole_at(p,gaps,side,x,0))options[side].push_back(x);
            if(holes==E[side]&&int(options[side].size())>=E[side])break;
        }
        if(int(options[side].size())<E[side])return false;
    }
    if(E[0]==1&&E[1]==1){
        for(int x:options[0])for(int y:options[1])
        if(hole_at(p,gaps,2,100*x+y,0))return true;
        return false;
    }
    return true;
}
// If the a-th integer after an interval is uncovered at the current
// basis, branch on shorter gap or equality with one of the 55 labels.
bool test(LP& p,const Gaps& gaps,int depth=0,int side=-1,int x=0){
    if(depth>32)abort();if(side==-1&&!refine(p,gaps))return false;
    for(auto g:gaps){
        F w=g.v-g.u;auto z=p.eval(w);
        if(z[N]<=0)continue;
        int a=1;for(;a<=55 && a*p.d<=z[N]+p.d-1;a++){
            bool hit=false;for(auto t:sides[g.h].pts)if(p.eval(t-g.u-a)[N]==0){hit=true;break;}
            if(!hit)break;
        }
        if((a-1)*p.d>=z[N])continue;
        LP q(p);if(q.add(F(a-1)-w)&&test(q,gaps,depth+1,side,x))return true;
        for(auto t:sides[g.h].pts){LP r(p);if(r.add(w-a)&&r.add(t-g.u-a)&&r.add(g.u+a-t)&&test(r,gaps,depth+1,side,x))return true;}
        return false;
    }
    if(holes>2)return true;
    return side==-1?valid(p,gaps):hole_at(p,gaps,side,x,depth);
}
void solve(int h,LP& p,Gaps& gaps);

// Traverse every subsequence of a shuffle of the two ordered lists.
// No interval skipped on one side is charged to the other.
// The prefix and suffix bounds use only the maximum number of available sites.
void walk(int h,LP& p,Gaps& gaps,int a,int b,Seg last,int cap,int remain){
    auto &s=sides[h];
    if(cap+remain+lim<s.S)return;
    if(cap+lim>=s.S){
        LP q(p);if(q.add(last.r+lim-s.S)){
            depthct[h]++;
            gaps.push_back({last.r,s.S,h,-1});
            if(h==0)solve(1,q,gaps);
            else {pairs++;if(test(q,gaps)){
                    ++refines;
                }}
            gaps.pop_back();
        }}
    for(int group=0;group<2;group++){
        int rest=remain;
        for(int i=group?b:a;i<(group?11:9);i++){
            Seg e=s.t[i];
            if(cap+rest+lim<s.S)break;
            rest-=e.len;
            if(!p.possible(e.r-1)||!p.possible(F(s.S-1)-e.l)||!p.possible(last.r+lim-e.l))continue;
            tried[h]++;LP q(p);
            if(!q.add(e.r-1)||!q.add(F(s.S-1)-e.l)||!q.add(last.r+lim-e.l)||
            !q.add(e.r+rest+lim-s.S)||!q.add(F(cap+lim)-e.l))continue;
            if(last.id>=0&&(last.id>=9||i>=9)&&(!q.add(e.l-last.l)||!q.add(e.r-last.r)))continue;
            gaps.push_back({last.r,e.l,h,i});
            walk(h,q,gaps,group?a:i+1,group?i+1:b,e,cap+e.len,rest);
            gaps.pop_back();
        }
    }
}
void solve(int h,LP& p,Gaps& gaps){
    walk(h,p,gaps,0,9,{0,0,0,-1},0,12*m-1-10*holes);
}
int main(int argc,char**argv){
    if(argc!=5&&argc!=6)return 2;
    int r0=atoi(argv[1]),s0=atoi(argv[2]),u=atoi(argv[3]),v=atoi(argv[4]);
    if(r0<s0||s0<20||r0>60||u<0||v<0||u+v>10)return 2;
    int r=r0+u,s=s0+v;R[0]=r;R[1]=s;E[0]=u;E[1]=v;holes=u+v;m=r+s+1;
    for(int i=0;i<2;i++){F x(i?s:r);for(int j=0;j<4;j++){x[i*4+j]=1;a[i][j]=x;}}
    build(0,r,s);build(1,s,r);sides[0].S=r0*(r0+1)/2+u;sides[1].S=s0*(s0+1)/2+v;
    LP q;
    Gaps gs;
    bool control=(argc==6);
    if(control){
        if(r0!=31||s0!=31||holes!=0)return 2;
        for(int j=0;j<8;j++){
            F x(j%4==3?-496:-62);
            x[j]=1;
            if(!q.add(x)||!q.add(F()-x))abort();
        }
    }
    solve(0,q,gs);
    cout<<r0<<","<<s0<<","<<u<<","<<v<<","<<depthct[0]<<","<<pairs<<","<<refines<<","<<pivots<<endl;
    return (refines>0)==control?0:1;
}
