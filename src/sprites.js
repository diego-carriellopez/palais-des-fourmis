/* =====================================================================
   sprites.js : Palais des fourmis, jeu de sprites 32 x 32 dessinés en code
   ---------------------------------------------------------------------
   Module autonome : aucune image, aucune bibliothèque, aucun réseau.
   Il ne dépend que de `document.createElement('canvas')`.

   Utilisation :
     <script src="sprites.js"> ; dans le jeu, tools/build.py colle ce fichier à la place du marqueur SPRITES
     const ART = PalaisArt.buildArt();        // ~0,3 s une seule fois au chargement
     ctx.imageSmoothingEnabled = false;
     ctx.drawImage(ART.hero.walk.d[f], x, y);

   Tous les sprites sont des <canvas> pré-rendus. Directions : d (bas), u (haut), l (gauche), r (droite).
   Une case du jeu = 32 px. Sauf mention, un sprite fait 32 x 32 et se dessine au coin de sa case.

   BONNET-VERT (32 x 32 ; les pieds touchent le bas de la case, en y+30)
     ART.hero.stand[d]          immobile
     ART.hero.walk[d][0..3]     marche, 4 images (≈ 8 images/s)
     ART.hero.attack[d][0..2]   coup d'épée, 64 x 64 : se dessine en (x-16, y-16) ; l'épée balaie -45° → +45°
     ART.hero.slash[d][0..2]    éclair de l'épée, 64 x 64, même position que attack, par-dessus
     ART.hero.shield[d]         bouclier levé (u = de dos, le bouclier est caché devant)
     ART.hero.hold              tient un objet au-dessus de la tête : objet 16 x 16 en (x+8, y-12)
     ART.hero.hurt              touché (à alterner avec PalaisArt.flash(...) pour clignoter)
     ART.hero.dead              allongé, yeux en croix

   L-1, ROBOT DU DOCTEUR L (32 x 32, d'après docs/palais-2/heros-robot.jpg ; face : main à gauche, canon à droite)
     ART.l1.stand[d], .walk[d][0..3], .shoot[d] (le canon vient de tirer), .hold, .hurt, .dead (mêmes règles que hero)
     ART.l1Ball.small (10 x 10), .big (20 x 20)   boules d'énergie vertes, centrées sur le tir
     ART.l1Charge.grow[0..3], .full[0..1]   charge du canon, 20 x 20 à centrer sur la bouche du canon (étincelles
                                qui se rassemblent, puis anneau plein qui palpite) ; facultatif, en plus de la teinte verte
     ART.item.capsule           capsule du Docteur L (16 x 16, coffret blanc et bleu marqué « L »)

   PALAIS 2, LE MONDE MÉCHANT
     ART.scorpionVert[d][0..1]  petit scorpion vert clair (pince), vu de dessus, 32 x 32, marche 2 images
     ART.scorpionVert.attack[d] pinces grandes ouvertes en avant ; .hit[d] éclair blanc
     ART.scorpionRose[d][0..1], .attack[d] (dard levé, gueule qui crache), .hit[d]   petit scorpion rose (crache)
     ART.poison[0..1]           crachat de poison 12 x 12 (centre en 6,6), 2 images
     ART.roiScorpion            boss 64 x 64 (2 x 2 cases, se dessine en x-16, y-16 d'une case comme la reine) :
                                .idle[0..1] (repos, respire), .walk[0..1], .tail (coup de queue), .pinch (coup de pinces),
                                .hit (éclair blanc), .dead (vaincu, couronne tombée)
     ART.piege.down / .half / .up   piège à pics : rentré, à moitié, sorti (32 x 32, plaque noire de la carte)
     ART.porteJaune.h[0..2] / .v[0..2]   porte jaune qui s'ouvre quand la salle est vidée : 0 ouverte, 1 à moitié, 2 fermée
     ART.trou                   trou 64 x 64 (2 x 2 cases) qui descend au sous-sol
     ART.floor.w[0..3]          sol blanc (étage du haut) ; ART.floor.m[0..3] sol marron (sous-sol, terrier)
     ART.wall2.face[0..2], .top[0..2]   murs gris du palais 2 (même usage que ART.wall)

   FOURMIS (32 x 32, vues de dessus) : k = g (jeune, vert), r (ado, rouge), o (adulte, orange)
     ART.ant[k][d][0..2]        marche, 3 images : jouer 0,1,2,1
     ART.ant[k].hit[d]          éclair blanc quand elle est touchée (1 à 2 images)

   BOSS (64 x 64 = 2 x 2 cases, tête vers le bas)
     ART.queen[0..2]            reine (sans ailes, gros gastre rayé) : 0 repos, 1 respire (gastre gonfle), 2 pond (un œuf sort en bas du ventre)
     ART.queenHit               éclair blanc
     ART.king[0..2]             roi (cape violette, plastron noir et or) : 0 repos, 1 respire, 2 crache le feu (mandibules ouvertes)
     ART.kingHit                éclair blanc
     ART.egg                    œuf 16 x 16
     ART.fireball[0..3]         boule de feu 20 x 20 (centre en 10,10)
     ART.laser.h[0..1]          rayon de tourelle horizontal, segment 32 x 10 à répéter
     ART.laser.v[0..1]          rayon vertical, segment 10 x 32

   SOLS, MURS
     ART.floor[k][0..3]         k = d (étage -1), o (RC), y (étage 1), l (étage 2) ; 4 variantes qui se raccordent
     ART.wall.face[0..2]        mur vu de face (rangée au-dessus du sol)
     ART.wall.faceMoss[0..2]    idem, avec mousse (étage -1)
     ART.wall.top[0..2]         dessus de mur
     ART.secret                 passage secret : mur de face avec une fine fissure
     ART.rubble                 gravats (fond transparent, à poser sur le sol après la bombe)

   DÉCOR (h = porte dans un mur horizontal, v = dans un mur vertical)
     ART.door.red.h / .v        porte à petite clé : rouge, barre noire, serrure dorée
     ART.door.big.h / .v        porte à grande clé : rouge, GROS pavé noir à liseré doré, grande serrure dorée
     ART.door.violet.h[0..2] / .v[0..2]   porte qui se referme : 0 ouverte, 1 à moitié, 2 fermée
     ART.ladder                 échelle violet clair qui descend dans un trou
     ART.carpet.v / vStart / vEnd / h / hStart / hEnd   tapis jaune-vert (bande, début et fin avec franges)
     ART.entrance               entrée noire du palais
     ART.block                  bloc vert à pousser
     ART.blue.up / .down        blocs bleus sortis / rentrés
     ART.orb[0..1]              orbe « pokéball » : 0 = orange en haut, 1 = bleu en haut
     ART.stairs                 escalier en colimaçon rose (fixe)
     ART.save.on / .off         point de sauvegarde (sceau rond, gemme cyan) : on = point de reprise actuel, off = éteint
     ART.chest.closed / .open   coffre
     ART.pot                    pot
     ART.turret                 tourelle (sans l'œil) ; ART.iris.idle / .charge = œil 9 x 9 à poser en (x+11.5+dx, y+9+dy)
     ART.torch[0..3]            torche murale animée (à poser sur un mur de face)

   OBJETS (16 x 16 ; au sol, centrés dans la case : x+8, y+8)
     ART.item.key, .bigKey, .jewel, .heart, .heartContainer, .heartPiece,
     ART.item.coin[0..3] (pièce qui tourne), .bomb[0..1] (mèche qui crépite),
     ART.item.arrow.r/.l/.u/.d, .bow, .boots, .potion
     ART.explosion[0..5]        explosion de bombe, 48 x 48, centrée sur la bombe (x-16, y-16 pour une case)

   HUD (16 x 16, à afficher × 2 ou × 3 avec image-rendering: pixelated)
     ART.hud.heartFull, .heartHalf, .heartEmpty, .key, .bigKey, .jewel, .heartPiece,
     ART.hud.coin, .bomb, .arrow, .bow, .boots, .potion

   Outils : PalaisArt.flash(canvas, couleur) -> silhouette unie (clignotement) ;
            PalaisArt.rotCanvas(canvas, quarts) ; PalaisArt.engine (moteur, pour ajouter des sprites).
   ===================================================================== */
(function(global){
'use strict';
const BAY=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]];
const bay=(x,y)=>(BAY[y&3][x&3]+.5)/16;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function hash(x,y){let n=(x*374761393+y*668265263)|0;n=(n^(n>>>13))*1274126177|0;return ((n^(n>>>16))>>>0)/4294967295;}
function rng(seed){let a=seed>>>0;return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
function hex2rgb(h){h=h.replace('#','');if(h.length===3)h=h.split('').map(c=>c+c).join('');const n=parseInt(h,16);return [n>>16&255,n>>8&255,n&255];}
function mix(a,b,t){const A=hex2rgb(a),B=hex2rgb(b);return '#'+A.map((v,i)=>Math.round(v+(B[i]-v)*t).toString(16).padStart(2,'0')).join('');}
const LV=(()=>{const l=Math.hypot(-.5,-.65,.75);return [-.5/l,-.65/l,.75/l];})();

/* ---------- palette : chaque matière = une rampe du plus sombre au plus clair ---------- */
const RAMP={};
function ramp(name,cols,opt){opt=opt||{};const r={c:cols,base:opt.base!=null?opt.base:Math.min(2,cols.length-1),detail:!!opt.detail,noOl:!!opt.noOl};
  r.rgb=cols.map(hex2rgb);
  r.olL=hex2rgb(opt.ol||mix(cols[0],'#1a1022',.55));
  r.olD=hex2rgb(mix(cols[0],'#08050c',.8));
  RAMP[name]=r;}
/* héros (dessin de l’enfant) */
ramp('cap',  ['#0b3d1f','#17652f','#2a9445','#4cc25a','#9be68a']);
ramp('pom',  ['#3a1a08','#5e2f12','#844521','#ab6634','#d08f55']);
ramp('hair', ['#8a5306','#c98f12','#f5cf33','#ffe673','#fff7c4']);
ramp('skin', ['#93492c','#d0835c','#f2b98e','#ffd5b0','#ffeedd']);
ramp('tun',  ['#0e4224','#1b6b36','#2b8f46','#46b45a','#86db7f']);
ramp('coll', ['#8a5c06','#cf9a14','#f2c62e','#ffe36a','#fff4b8']);
ramp('belt', ['#7d3c48','#b9707a','#e8a8a0','#f7cdc5','#fff0ec']);
ramp('buck', ['#3a1a08','#6a3a1c','#8a5a2b','#b07a48','#d8a870'],{detail:true});
ramp('pant', ['#0a3424','#125238','#1c744c','#2d9764','#57be88']);
ramp('boot', ['#4a2207','#7e4113','#b8631f','#da8a3c','#f4b46c']);
ramp('shield',['#0f3778','#1d5fb4','#38a8e8','#7ed0ff','#d4f2ff']);
ramp('shRim',['#0a1f4a','#16337a','#2a4fa8','#3f6fd6','#6a94f5']);
ramp('blade',['#3a404c','#6d7684','#aeb6c2','#dbe1ea','#ffffff']);
ramp('guard',['#101a4a','#1e2c80','#2a3a9a','#4a5cc8','#8090f0']);
ramp('grip', ['#3a1a08','#5e2f12','#844521','#ab6634','#d08f55']);
ramp('jewel',['#6a0a0a','#b81e1e','#e0302a','#ff6a5a','#ffc0b0'],{detail:true});
ramp('ink',  ['#1b1626'],{detail:true});
ramp('white',['#ffffff'],{detail:true});
ramp('iris', ['#2a6bd0'],{detail:true});
ramp('nose', ['#e0402a'],{detail:true});
ramp('blush',['#f7a08f'],{detail:true});
ramp('mouth',['#6a2e2e'],{detail:true});
/* fourmis : vert clair = jeune, rouge = ado, orange = adulte (légende de la carte) */
ramp('antG', ['#173a12','#2f6e22','#4f9e34','#66bd45','#9ad86a','#d4f7a8'],{base:3});
ramp('antR', ['#3d0808','#7a1414','#b02420','#d8302a','#ff6a50','#ffb4a0'],{base:3});
ramp('antO', ['#3a1406','#7a300e','#ad4616','#d0561c','#f58a40','#ffc890'],{base:3});
/* décor */
ramp('wall', ['#202228','#363940','#4c5058','#5d626b','#80858f','#a6abb5','#c8ccd4'],{base:4});
ramp('moss', ['#1c3a14','#2f5a1e','#4a7a2a','#6b9a3a','#9cc45a'],{detail:true});
ramp('fd',   ['#2a160b','#45230f','#5c311a','#6e3c20','#85492a','#a0603a'],{base:3});      /* étage -1 */
ramp('fo',   ['#5e2a0e','#94461a','#b55a25','#c8662b','#df8445','#f0a76a'],{base:3});      /* RC */
ramp('fy',   ['#8a5a08','#bf850e','#dea016','#efb21c','#fccd54','#ffe69a'],{base:3});      /* étage 1 */
ramp('fl',   ['#b06a45','#d38c5c','#e9a675','#f6b886','#ffd2aa','#fff0e0'],{base:3});      /* étage 2 */
ramp('chB',  ['#0f1f52','#1c3578','#2a4fa8','#3f6fd6','#7aa0ff']);
ramp('chL',  ['#1c5a8a','#3a90c8','#6cc8f5','#a6e4ff','#e0f6ff']);
ramp('gold', ['#6a4a08','#b8861a','#f2c230','#ffe066','#fff6c0']);
ramp('dark', ['#06070f','#0e1430','#16204a']);
ramp('clay', ['#4a220c','#7d4222','#b0683a','#d48a52','#f0b47e']);
ramp('clayD',['#3a1806','#5e2f12','#7d4222'],{detail:true});
ramp('tur',  ['#04100b','#0a2017','#14392b','#1f5240','#2e6e57','#4a8c72']);
ramp('stone',['#2e343c','#4b525c','#69727f','#8d96a3','#c5ccd6']);
ramp('scl',  ['#8a92a0','#c3c9d3','#e6e9ef','#ffffff']);
ramp('redEye',['#5a0808','#a01414','#e22d20','#ff6a3a','#ffd0a0']);
ramp('pink', ['#4a1030','#7a2550','#b0457a','#ee91b6','#ffc2da','#ffe3ef'],{base:3});
ramp('pinkW',['#3a0c26','#5e1a40','#8a2f5c','#b0457a','#d8689a']);
ramp('iron', ['#15161a','#2a2c33','#454852','#6a6e7a']);
ramp('flame',['#7a1a08','#d8401a','#ff8a1a','#ffd04a','#fff6c0'],{noOl:true});
ramp('wood', ['#2e1606','#4e2a10','#6e3e1a','#8e5428']);
/* L-1, le robot du Docteur L (dessin de la famille, docs/palais-2/heros-robot.jpg) : PROVISOIRE, l'artiste le reprendra */
ramp('l1B',  ['#0a1c52','#13358f','#1d55c4','#3a7ae6','#86b8ff']);   /* armure bleue */
ramp('l1D',  ['#060f30','#0c2160','#14327f']);                       /* articulations, bouche du canon */
ramp('l1L',  ['#3f6f9e','#78acd8','#b2d8f2','#e2f4ff']);             /* col et bande bleu clair */
ramp('l1F',  ['#7a3a0a','#c0681c','#e8973c','#f7b765','#ffdca2']);   /* visage orange */
ramp('l1G',  ['#0a4a10','#1f8c24','#46c83c','#8cf27a','#e0ffd0']);   /* boules d'énergie vertes */

/* ---------- grille ---------- */
function Grid(w,h){this.w=w;this.h=h;this.m=new Array(w*h).fill(null);this.s=new Int8Array(w*h).fill(-1);}
Grid.prototype.set=function(x,y,m,s){x=Math.floor(x);y=Math.floor(y);if(x<0||y<0||x>=this.w||y>=this.h)return;const i=y*this.w+x;this.m[i]=m;this.s[i]=(s==null?-1:s);};
Grid.prototype.mat=function(x,y){if(x<0||y<0||x>=this.w||y>=this.h)return null;return this.m[y*this.w+x];};
Grid.prototype.tone=function(x,y,d){x=Math.floor(x);y=Math.floor(y);if(x<0||y<0||x>=this.w||y>=this.h)return;const i=y*this.w+x;if(!this.m[i])return;const n=RAMP[this.m[i]].c.length;let s=this.s[i];if(s<0)s=RAMP[this.m[i]].base;this.s[i]=clamp(s+d,0,n-1);};
function mirror(g){const n=new Grid(g.w,g.h);for(let y=0;y<g.h;y++)for(let x=0;x<g.w;x++){const i=y*g.w+x,j=y*g.w+(g.w-1-x);n.m[j]=g.m[i];n.s[j]=g.s[i];}return n;}

/* peindre des lignes de texte : une lettre = une matière (et une teinte imposée ou auto) */
function paint(g,ox,oy,rows,leg,flip){
  rows.forEach((r,j)=>{
    for(let i=0;i<r.length;i++){const ch=r[i];if(ch==='.')continue;const L=leg[ch];
      if(!L){console.error('lettre inconnue '+ch);continue;}
      g.set(flip?ox+r.length-1-i:ox+i,oy+j,L[0],L[1]);}
  });
}
function rect(g,x,y,w,h,m,s){for(let j=0;j<h;j++)for(let i=0;i<w;i++)g.set(x+i,y+j,m,s);}
function sphereIdx(l,n,x,y,lo){let f=(l+.3)/1.3*(n-1);if(l>.965)return n-1;f=clamp(f,0,n-1.001);let i=Math.floor(f);if(f-i>bay(x,y))i++;return clamp(i,lo==null?1:lo,n-1);}
/* ellipse ombrée comme une sphère (mode 'sph'), ou teinte imposée / auto */
function ell(g,cx,cy,rx,ry,m,mode){
  for(let y=Math.floor(cy-ry-1);y<=Math.ceil(cy+ry+1);y++)for(let x=Math.floor(cx-rx-1);x<=Math.ceil(cx+rx+1);x++){
    const nx=(x+.5-cx)/rx,ny=(y+.5-cy)/ry,d=nx*nx+ny*ny;if(d>1)continue;
    if(mode==='sph'){const nz=Math.sqrt(1-d);g.set(x,y,m,sphereIdx(nx*LV[0]+ny*LV[1]+nz*LV[2],RAMP[m].c.length,x,y));}
    else g.set(x,y,m,mode);
  }
}
function line(g,x0,y0,x1,y1,m,s){x0=Math.round(x0);y0=Math.round(y0);x1=Math.round(x1);y1=Math.round(y1);
  const dx=Math.abs(x1-x0),dy=-Math.abs(y1-y0),sx=x0<x1?1:-1,sy=y0<y1?1:-1;let e=dx+dy;
  for(;;){g.set(x0,y0,m,s);if(x0===x1&&y0===y1)break;const e2=2*e;if(e2>=dy){e+=dy;x0+=sx;}if(e2<=dx){e+=dx;y0+=sy;}}}

/* ombrage automatique : liseré clair en haut/à gauche, sombre en bas/à droite, tramage léger */
function shadePass(g){
  const {w,h}=g,out=new Int8Array(w*h);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const i=y*w+x,m=g.m[i];if(!m)continue;const R=RAMP[m],n=R.c.length;
    if(g.s[i]>=0){out[i]=Math.min(g.s[i],n-1);continue;}
    if(n===1){out[i]=0;continue;}
    const same=(dx,dy)=>{const k=g.mat(x+dx,y+dy);return k===m||(k&&RAMP[k].detail&&!R.detail);};
    const up=!same(0,-1),dn=!same(0,1),lf=!same(-1,0),rt=!same(1,0),b=R.base;let v=b;
    if(up&&!dn)v++;if(lf&&!rt)v++;if(dn&&!up)v--;if(rt&&!lf)v--;
    if(v===b&&!dn&&!same(0,2)&&((x+y)&1))v--;
    out[i]=clamp(v,1,n-1);
  }
  return out;
}
/* rendu : grille -> canvas hors écran (contour sélectif + coins adoucis) */
function render(g,opt){
  opt=opt||{};const {w,h}=g;const cv=document.createElement('canvas');cv.width=w;cv.height=h;
  const c=cv.getContext('2d'),img=c.createImageData(w,h),d=img.data,sh=shadePass(g),op=new Uint8Array(w*h);
  for(let i=0;i<w*h;i++){const m=g.m[i];if(!m)continue;const col=RAMP[m].rgb[sh[i]];d[i*4]=col[0];d[i*4+1]=col[1];d[i*4+2]=col[2];d[i*4+3]=255;op[i]=1;}
  if(opt.outline!==false){
    const ol=new Uint8Array(w*h),olc=new Array(w*h);
    for(let y=0;y<h;y++)for(let x=0;x<w;x++){
      const i=y*w+x;if(op[i])continue;let lit=null,dk=null;
      const chk=(dx,dy,isLit)=>{const X=x+dx,Y=y+dy;if(X<0||Y<0||X>=w||Y>=h)return;const j=Y*w+X;if(!op[j])return;const R=RAMP[g.m[j]];if(R.noOl)return;if(isLit)lit=lit||R;else dk=dk||R;};
      chk(0,1,true);chk(1,0,true);chk(0,-1,false);chk(-1,0,false);
      if(lit||dk){const col=dk?dk.olD:lit.olL;d[i*4]=col[0];d[i*4+1]=col[1];d[i*4+2]=col[2];d[i*4+3]=255;ol[i]=1;olc[i]=col;}
    }
    /* anti-crénelage : un coin rentrant du contour reçoit un pixel à demi transparent */
    for(let y=1;y<h-1;y++)for(let x=1;x<w-1;x++){
      const i=y*w+x;if(op[i]||ol[i])continue;
      const L=ol[i-1],Rr=ol[i+1],U=ol[i-w],D=ol[i+w];
      if((L||Rr)&&(U||D)){const col=olc[L?i-1:i+1];d[i*4]=col[0];d[i*4+1]=col[1];d[i*4+2]=col[2];d[i*4+3]=96;}
    }
  }
  c.putImageData(img,0,0);return cv;
}

/* ---------- outils de grille supplémentaires ---------- */
function transpose(g){const n=new Grid(g.h,g.w);for(let y=0;y<g.h;y++)for(let x=0;x<g.w;x++){const i=y*g.w+x,j=x*g.h+y;n.m[j]=g.m[i];n.s[j]=g.s[i];}return n;}
function mirrorV(g){const n=new Grid(g.w,g.h);for(let y=0;y<g.h;y++)for(let x=0;x<g.w;x++){const i=y*g.w+x,j=(g.h-1-y)*g.w+x;n.m[j]=g.m[i];n.s[j]=g.s[i];}return n;}
const rotCW=g=>mirror(transpose(g));      /* quart de tour dans le sens des aiguilles d'une montre */
function blit(dst,src,ox,oy){for(let y=0;y<src.h;y++)for(let x=0;x<src.w;x++){const i=y*src.w+x;if(src.m[i])dst.set(ox+x,oy+y,src.m[i],src.s[i]);}}
function cv(w,h,fn){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.imageSmoothingEnabled=false;if(fn)fn(x,c);return c;}
/* silhouette d'une seule couleur (éclair blanc quand on est touché) */
function flash(src,col){return cv(src.width,src.height,x=>{x.drawImage(src,0,0);x.globalCompositeOperation='source-atop';x.fillStyle=col||'#ffffff';x.fillRect(0,0,src.width,src.height);});}
function rotCanvas(src,quarter){const w=quarter%2?src.height:src.width,h=quarter%2?src.width:src.height;
  return cv(w,h,x=>{x.translate(w/2,h/2);x.rotate(quarter*Math.PI/2);x.drawImage(src,-src.width/2,-src.height/2);});}

/* =====================================================================
   BONNET-VERT (d’après le dessin de l’enfant) : 32 x 32
   ===================================================================== */
const HL={
  c:['cap',-1],C:['cap',1],p:['pom',-1],h:['hair',-1],H:['hair',1],s:['skin',-1],x:['skin',1],
  w:['white',0],k:['ink',0],i:['iris',0],n:['nose',0],r:['blush',0],m:['mouth',0],
  y:['coll',-1],t:['tun',-1],T:['tun',1],b:['belt',-1],u:['buck',-1],
  q:['pant',-1],Q:['pant',1],o:['boot',-1],O:['boot',1],l:['ink',0],
  B:['shield',-1],W:['shield',4],E:['shRim',2],e:['blade',4],f:['blade',2],v:['guard',-1],g:['grip',-1],j:['jewel',3],
  S:['tun',3],D:['tun',0]
};
const CAP_D=[
'...............pp...',
'............cccppp..',
'..........ccccccpp..',
'.......ccccccccc....',
'.....cccccCccccc....',
'...ccccccccCcccc....',
'.ccccccccccccCcc....',
'CCCCCCCCCCCCCCCC....'];
const HEAD_D=CAP_D.concat([
'hhhhhhhhhhhhhhhh',
'hhhHhhhhhhHhhhhh',
'hhxxhxxxxxxhxxhh',
'hhswwsssssswwshh',
'hhskksssssskkshh',
'hhsiissnnssiishh',
'hhrrsmssssmsrrhh',
'.hxssmmmmmmssxh.',
'...xxssssssxx...']);
const HEAD_U=CAP_D.concat([
'hhhhhhhhhhhhhhhh',
'hhhHhhhhhhHhhhhh',
'hhHhhhHhhhhHhhhh',
'hhHhhhHhhhhHhHhh',
'hHhhhhHhhhhhhHhh',
'hHhhhhHhhhhhhHhh',
'hhHhhHhhhhhHhhhh',
'.hhHhhhhhhhHhhh.',
'....xssssssx....']);
/* profil droit, redessiné : bonnet qui retombe derrière, oreille, nez, menton */
const HEAD_R=[
'.....cccccccc......',
'...ccccccccccccc...',
'..cccccccCcccccccc.',
'.ccccccccccCcccccc.',
'.ccccccccccccCCCCCC',
'cccchhhhhhhhhhhhhh.',
'ccc.hhHhhhHhhhhxxx.',
'pcc.hHhhhHhxxsssss.',
'ppp.hHhhxxhssswkss.',
'.pp.hHhxsxhsssikssn',
'.p..hhhhxxhssrrssss',
'....hhhhhhsssssmm..',
'.....hhhhhxsssss...',
'.......hhh.xxxx....'];
const BODY_D=[
'..yyyyyyyyyyyy..',
'ttttyyyyyyyytttt',
'ttttttyyyytttttt',
'ttTttttttttttTtt',
'ttTttttttttttTtt',
'ssTbbbbuubbbbTss',
'..tttttttttttt..',
'..tTtttTTtttTt..'];
const BODY_U=[
'..yyyyyyyyyyyy..',
'tttttttttttttttt',
'tttttttTTttttttt',
'ttTttttttttttTtt',
'ttTttttttttttTtt',
'ssTbbbbbbbbbbTss',
'..tttttttttttt..',
'..tTtttTTtttTt..'];
/* buste sans les mains (bras dessinés à part) */
const BODY_D_NOARM=BODY_D.map((r,i)=>i===5?'..Tbbbbuubbbbt..':r);
const BODY_R=[
'..yyyyyyy....',
'.ttyyyyyttt..',
'tttttttttttt.',
'ttTttttttttt.',
'ttTtttttttttt',
'bbbbbbbbbuubb',
'tttttttttttt.',
'tTttTtttTttt.'];
const SHIELD=[
'EEEEEEE',
'EBBBBBE',
'EBBWBBE',
'EBWWWBE',
'EBBWBBE',
'EBBWBBE',
'.EBBBE.',
'..EBE..',
'...E...'];
const SHIELD_BIG=[
'.EEEEEEEE.',
'EEBBBBBBEE',
'EBBBWWBBBE',
'EBBBWWBBBE',
'EBWWWWWWBE',
'EBWWWWWWBE',
'EBBBWWBBBE',
'EBBBWWBBBE',
'.EBBWWBBE.',
'..EBBBBE..',
'...EBBE...',
'....EE....'];
const SHIELD_BACK=[
'EEEEEEE',
'EEEEEEE',
'EgggggE',
'EEEEEEE',
'EgggggE',
'EEEEEEE',
'.EEEEE.',
'..EEE..',
'...E...'];
const SHIELD_SIDE=['.EE.','EBBE','EBWE','EWWE','EBWE','EBBE','.EBE','..E.'];
const SHIELD_FRONT_R=['.EE..','EBBE.','EBWBE','EWWWE','EBWBE','EBWBE','EBBBE','.EBE.','..E..'];
/* épée levée : garde à 3 bijoux (deux sur la garde, un au centre) */
const SWORD_UP=[
'..e...',
'..ef..',
'..ef..',
'..ef..',
'..ef..',
'..ef..',
'..ef..',
'..ef..',
'..ef..',
'..ef..',
'vjvvjv',
'..jj..',
'..gg..',
'..gg..',
'..vv..'];

/* visage : variantes (yeux et bouche redessinés par-dessus HEAD_D, tête posée en ox,oy) */
function face(g,ox,oy,kind){
  if(kind==='normal')return;
  for(const ex of [3,4,11,12])for(let y=11;y<14;y++)g.set(ox+ex,oy+y,'skin',-1);
  for(let x=5;x<11;x++){g.set(ox+x,oy+14,'skin',-1);g.set(ox+x,oy+15,'skin',-1);}
  g.set(ox+7,oy+13,'nose',0);g.set(ox+8,oy+13,'nose',0);
  const K=(x,y)=>g.set(ox+x,oy+y,'ink',0),M=(x,y)=>g.set(ox+x,oy+y,'mouth',0);
  if(kind==='hurt'){          /* yeux plissés > <, bouche ouverte */
    K(3,11);K(4,12);K(3,13);K(12,11);K(11,12);K(12,13);
    for(let x=6;x<10;x++){M(x,14);M(x,15);}g.set(ox+7,oy+15,'white',0);
  }else if(kind==='dead'){    /* yeux en croix */
    for(const ex of [2,11]){K(ex,11);K(ex+2,11);K(ex+1,12);K(ex,13);K(ex+2,13);}
    for(let x=6;x<10;x++)M(x,15);
  }else if(kind==='happy'){   /* yeux fermés de joie, grand sourire */
    K(2,12);K(3,11);K(4,11);K(5,12);K(10,12);K(11,11);K(12,11);K(13,12);
    M(5,14);M(10,14);for(let x=6;x<10;x++)M(x,15);g.set(ox+6,oy+14,'white',0);g.set(ox+7,oy+14,'white',0);g.set(ox+8,oy+14,'white',0);g.set(ox+9,oy+14,'white',0);
  }
}
function frontLegs(g,lift){ /* lift = [gauche, droite] : 1 = pied levé */
  [[10,lift[0]],[17,lift[1]]].forEach(([x,l])=>{
    const bt=27-l;
    for(let y=25;y<bt;y++)rect(g,x,y,5,1,'pant',-1);
    paint(g,x,bt,['ooooo','oolOo','oolOo','OOOOO'],HL);
  });
}
/* jambes de profil : pose 0 = jambe proche devant, 1 = croisement, 2 = jambe proche derrière, 3 = croisement (pied levé) */
function sideLegs(g,pose){
  const P=[[19,12,0,0],[16,14,1,0],[12,19,0,0],[16,14,0,1]][pose];   /* [x proche, x loin, levée proche, levée loin] */
  const leg=(x,l,far)=>{
    const bt=27-l;rect(g,x+1,25,3,bt-25,'pant',far?1:-1);
    paint(g,x,bt,far?['OOOO.','OOOO.','OOOOO','OOOOO']:['oooo.','oolo.','oolOo','OOOOO'],HL);
  };
  leg(P[1],P[3],true);leg(P[0],P[2],false);
}
/* walk : 4 images (0..3). Pied gauche levé, croisement, pied droit levé, croisement */
const WALK_LIFT=[[1,0],[0,0],[0,1],[0,0]],WALK_BOB=[0,1,0,1];
function heroGrid(dir,frame,opt){
  opt=opt||{};
  if(dir==='l')return mirror(heroGrid('r',frame,opt));
  const g=new Grid(32,32),st=frame<0;           /* frame -1 = immobile */
  const f=st?0:frame,b=st?0:WALK_BOB[f],lift=st?[0,0]:WALK_LIFT[f];
  const sw=st?0:(f===0?1:f===2?-1:0);            /* balancement des bras */
  if(dir==='d'){
    if(!opt.noSword)paint(g,23,8+b+Math.max(0,-sw),SWORD_UP,HL);
    frontLegs(g,lift);
    paint(g,8,0+b,HEAD_D,HL);face(g,8,0+b,opt.face||'normal');paint(g,8,17+b,BODY_D,HL);
    if(!opt.noSword)g.set(24,22+b+Math.max(0,-sw),'skin',-1);
    if(!opt.noShield)paint(g,2,18+b+Math.max(0,sw),SHIELD,HL);
  }else if(dir==='u'){
    if(!opt.noShield)paint(g,23,18+b,SHIELD_BACK,HL);
    frontLegs(g,lift[0]||lift[1]?[lift[1],lift[0]]:lift);
    paint(g,8,0+b,HEAD_U,HL);paint(g,8,17+b,BODY_U,HL);
    if(!opt.noSword){paint(g,3,8+b+Math.max(0,sw),SWORD_UP,HL);g.set(7,22+b+Math.max(0,sw),'skin',-1);}
  }else{
    const pose=st?1:f;
    if(!opt.noShield)paint(g,9,18+b,SHIELD_SIDE,HL);
    sideLegs(g,st?1:pose);if(st){/* immobile : les deux pieds au sol */}
    const sy=8+b+(pose===0?1:0);
    if(!opt.noSword)paint(g,24,sy,SWORD_UP,HL);
    paint(g,6,2+b,HEAD_R,HL);paint(g,11,17+b,BODY_R,HL);
    if(!opt.noSword){rect(g,22,19+b,3,2,'tun',-1);rect(g,25,sy+12,2,2,'skin',-1);}
  }
  return g;
}
/* bouclier levé : le grand bouclier couvre le buste */
function heroShieldGrid(dir){
  if(dir==='l')return mirror(heroShieldGrid('r'));
  if(dir==='u')return heroGrid('u',-1,{noShield:true});
  const g=new Grid(32,32);
  if(dir==='d'){
    paint(g,24,14,SWORD_UP.slice(0,13),HL);
    frontLegs(g,[0,0]);
    paint(g,8,0,HEAD_D,HL);face(g,8,0,'normal');paint(g,8,17,BODY_D,HL);
    g.set(25,25,'skin',-1);g.set(26,25,'skin',-1);
    paint(g,11,15,SHIELD_BIG,HL);
  }else{
    sideLegs(g,0);
    paint(g,6,2,HEAD_R,HL);paint(g,11,17,BODY_R,HL);
    paint(g,24,12,SHIELD_FRONT_R,HL);rect(g,22,19,2,2,'tun',-1);
  }
  return g;
}
/* tient un objet au-dessus de la tête (l'objet 16x16 se dessine en x+8, y-12) */
function heroHoldGrid(){
  const g=new Grid(32,32);
  frontLegs(g,[0,0]);
  for(const ax of [4,24]){rect(g,ax,16,4,4,'tun',-1);rect(g,ax,6,4,10,'skin',-1);rect(g,ax,3,4,3,'skin',3);}
  paint(g,8,1,HEAD_D,HL);face(g,8,1,'happy');paint(g,8,18,BODY_D_NOARM,HL);
  return g;
}
function heroHurtGrid(){
  const g=new Grid(32,32);
  frontLegs(g,[1,1]);
  paint(g,8,1,HEAD_D,HL);face(g,8,1,'hurt');paint(g,8,18,BODY_D_NOARM,HL);
  rect(g,5,19,3,3,'tun',-1);rect(g,3,17,3,3,'skin',-1);rect(g,24,19,3,3,'tun',-1);rect(g,26,17,3,3,'skin',-1);
  return g;
}
function heroDeadGrid(){
  const g=new Grid(32,32);
  frontLegs(g,[0,0]);
  paint(g,8,0,HEAD_D,HL);face(g,8,0,'dead');paint(g,8,17,BODY_D,HL);
  return rotCW(g);
}
/* ---------- attaque : canvas 64 x 64, Bonnet-Vert au centre (sa case = 16..47) ----------
   3 images : l'épée balaie de -45° à +45° autour de la direction */
function swordLine(g,hx,hy,ang,len){
  const ca=Math.cos(ang),sa=Math.sin(ang),px=-sa,py=ca;
  /* lame : 2 pixels de large, tranchant clair côté lumière */
  for(let k=4;k<=len;k+=.5){const x=hx+ca*k,y=hy+sa*k;g.set(x,y,'blade',k>len-1.5?4:3);g.set(x+px*.9,y+py*.9,'blade',k>len-1.5?3:2);}
  g.set(hx+ca*(len+1),hy+sa*(len+1),'blade',4);
  /* garde (perpendiculaire) avec deux bijoux */
  for(let k=-3;k<=3;k++){const x=hx+ca*3+px*k,y=hy+sa*3+py*k;g.set(x,y,Math.abs(k)===2?'jewel':'guard',Math.abs(k)===2?3:2);}
  for(let k=0;k<3;k++)g.set(hx+ca*k,hy+sa*k,'grip',2);
}
function heroAttackGrid(dir,f){
  if(dir==='l')return mirror(heroAttackGrid('r',f));
  const g=new Grid(64,64),O=16,sweep=[-1,0,1][f]*Math.PI/4;
  if(dir==='d'){
    const a=Math.PI/2+sweep;
    paint(g,O+8,O+0,HEAD_D,HL);paint(g,O+8,O+17,BODY_D_NOARM,HL);
    frontLegs({set:(x,y,m,s)=>g.set(x+O,y+O,m,s)},[0,1]);
    rect(g,O+9,O+19,3,3,'tun',3);rect(g,O+20,O+19,3,3,'tun',1);
    rect(g,O+13,O+22,6,3,'skin',-1);
    paint(g,O+2,O+17,SHIELD,HL);
    swordLine(g,O+16,O+24,a,17);
  }else if(dir==='u'){
    const a=-Math.PI/2+sweep;
    swordLine(g,O+16,O+12,a,18);
    paint(g,O+23,O+18,SHIELD_BACK,HL);
    frontLegs({set:(x,y,m,s)=>g.set(x+O,y+O,m,s)},[1,0]);
    paint(g,O+8,O+1,HEAD_U,HL);paint(g,O+8,O+18,BODY_U.map((r,i)=>i===5?'..Tbbbbbbbbbbt..':r),HL);
    rect(g,O+5,O+15,3,4,'tun',-1);rect(g,O+24,O+15,3,4,'tun',-1);
  }else{
    const a=sweep;
    paint(g,O+9,O+18,SHIELD_SIDE,HL);
    const gl={set:(x,y,m,s)=>g.set(x+O,y+O,m,s)};sideLegs(gl,0);
    paint(g,O+6,O+2,HEAD_R,HL);paint(g,O+11,O+17,BODY_R,HL);
    rect(g,O+22,O+19,4,2,'tun',-1);rect(g,O+26,O+19,2,2,'skin',-1);
    swordLine(g,O+27,O+20,a,18);
  }
  return g;
}
/* éclair de l'épée, 64 x 64, aligné sur l'attaque : arc autour de la main */
function slashCanvas(dir,f){
  const H={d:[32,40,Math.PI/2],u:[32,28,-Math.PI/2],r:[43,36,0],l:[21,36,Math.PI]}[dir];
  const span=[[-.85,-.15],[-.55,.45],[-.1,.85]][f];
  return cv(64,64,x=>{
    x.lineCap='round';
    const s=dir==='l'?-1:1;
    [['rgba(110,200,255,.35)',8,24],['rgba(190,240,255,.8)',4.5,22],['#ffffff',2,21]].forEach(([col,w,r])=>{
      x.strokeStyle=col;x.lineWidth=w;x.beginPath();
      const a0=H[2]+span[0]*s,a1=H[2]+span[1]*s;x.arc(H[0],H[1],r,Math.min(a0,a1),Math.max(a0,a1));x.stroke();});
  });
}

/* =====================================================================
   FOURMIS (vues de dessus), ombrées APRÈS rotation : la lumière reste en haut à gauche
   3 images de marche (démarche en trépied) ; le jeu les joue 0,1,2,1
   ===================================================================== */
const ANTK={g:{m:'antG',sc:.82},r:{m:'antR',sc:.92,brow:true},o:{m:'antO',sc:1,mand:true}};
const LEG_OFF=[2.2,.5,-1.2];
function antGrid(kind,dir,frame){
  const K=ANTK[kind],m=K.m,sc=K.sc,g=new Grid(32,32);
  const tf=(lx,ly)=>{lx=16+(lx-16)*sc;ly=16+(ly-16)*sc;const dx=lx-16,dy=ly-16;
    if(dir==='l')return[16-dx,16+dy];if(dir==='d')return[16-dy,16+dx];if(dir==='u')return[16+dy,16-dx];return[lx,ly];};
  const sw=dir==='u'||dir==='d';
  const E=(cx,cy,rx,ry,mm,mode)=>{const p=tf(cx,cy);ell(g,p[0],p[1],(sw?ry:rx)*sc,(sw?rx:ry)*sc,mm,mode);};
  const L=(pts,mm,s)=>{for(let i=0;i<pts.length-1;i++){const a=tf(pts[i][0],pts[i][1]),b=tf(pts[i+1][0],pts[i+1][1]);line(g,a[0],a[1],b[0],b[1],mm,s);}};
  const P=(lx,ly,mm,s)=>{const p=tf(lx+.5,ly+.5);g.set(p[0],p[1],mm,s);};
  const legs=[[19,[22.5,9.5],[25.5,5.5]],[17,[17,8.5],[15.5,4.5]],[15,[12,9.5],[8.5,6]]];
  legs.forEach((L3,i)=>{[-1,1].forEach(side=>{
    const grp=(i+(side>0?1:0))%2,sh=LEG_OFF[grp?frame:2-frame];
    const y=v=>16+(v-16)*side*-1;
    const root=[L3[0],y(13.5)],knee=[L3[1][0]+sh*.5,y(L3[1][1])],tip=[L3[2][0]+sh,y(L3[2][1])];
    L([root,knee,tip],m,1);
  });});
  [-1,1].forEach(side=>{const y=v=>16+(v-16)*side*-1;const wig=[0,1,0][frame]*(side>0?1:-1);L([[26,y(12.5)],[27.5,y(8.5)],[30.5,y(7.5)+wig]],m,1);});
  E(8.5,16,7.6,6.4,m,'sph');
  E(14.6,16,1.6,1.4,m,'sph');
  E(17.6,16,3.2,3.3,m,'sph');
  E(24,16,4.9,5.1,m,'sph');
  for(const lx of [6,10])for(let ly=9;ly<23;ly++){const p=tf(lx+.5,ly+.5);if(g.mat(p[0],p[1])===m)g.tone(p[0],p[1],-1);}
  if(K.mand){const o=frame===1?1:0;L([[27.5,13.5],[30.5,13.5-o],[31,15]],m,0);L([[27.5,18.5],[30.5,18.5+o],[31,17]],m,0);}
  else{L([[28,14.5],[30,15]],m,1);L([[28,17.5],[30,17]],m,1);}
  for(let ly=13;ly<19;ly++)for(const lx of [13,14,15]){const p=tf(lx+.5,ly+.5);if(g.mat(p[0],p[1])===m)g.tone(p[0],p[1],-1);}
  [[23,11,-1],[23,18,1]].forEach(([ex,ey,sd])=>{
    for(let j=0;j<3;j++)for(let i=0;i<3;i++)P(ex+i,ey+j,'white',0);
    P(ex+2,ey+1,'ink',0);P(ex+2,ey+(sd<0?2:0),'ink',0);P(ex+1,ey+1,'ink',0);
  });
  if(K.brow){P(22,10,'ink',0);P(23,10,'ink',0);P(24,10,'ink',0);P(25,11,'ink',0);P(22,21,'ink',0);P(23,21,'ink',0);P(24,21,'ink',0);P(25,20,'ink',0);}
  return g;
}

/* =====================================================================
   BOSS 64 x 64, debout face au joueur (vue de trois quarts face)
   Anatomie d'une vraie fourmi : tête (antennes coudées, mandibules), thorax,
   pétiole (le nœud de la « taille »), gastre (le ventre), 6 pattes articulées
   attachées au thorax. Deux silhouettes opposées pour qu'un enfant les distingue :
   reine : petite tête douce, sans ailes (cicatrices dorées), ÉNORME gastre rond rayé rouge et crème
           (le ventre gonflé d'œufs des vraies reines), petite couronne, pond des œufs
   roi   : grosse tête carrée aux grandes mandibules, plastron noir et or, cape violette
           de roi qui s'évase jusqu'au sol, gastre rouge plus mince, grande couronne, crache du feu
   ===================================================================== */
function thick(g,pts,m,s){for(let i=0;i<pts.length-1;i++){const [a,b]=[pts[i],pts[i+1]];line(g,a[0],a[1],b[0],b[1],m,s);line(g,a[0]+1,a[1],b[0]+1,b[1],m,s);line(g,a[0],a[1]+1,b[0],b[1]+1,m,s==null||s<0?s:Math.max(0,s-1));}}
function crown(g,cx,top,w,jew){
  const h=7,x0=Math.round(cx-w/2);
  for(let x=0;x<w;x++){                       /* bandeau */
    for(let y=top+3;y<top+h;y++)g.set(x0+x,y,'gold',y===top+3?4:y===top+h-1?1:(x<2?3:2));
  }
  const pk=w>12?5:3;                          /* pointes */
  for(let k=0;k<pk;k++){const px=Math.round(x0+(w-1)*k/(pk-1));for(let y=0;y<3;y++){g.set(px,top+y,'gold',y===0?4:3);if(y>0){g.set(px-1,top+y,'gold',2);g.set(px+1,top+y,'gold',2);}}g.set(px,top-1,'gold',4);}
  /* pierres */
  const js=jew||3;for(let k=0;k<js;k++){const jx=Math.round(x0+2+(w-5)*k/(js-1));g.set(jx,top+4,'jewel',3);g.set(jx+1,top+4,'jewel',2);g.set(jx,top+5,'jewel',1);g.set(jx+1,top+5,'jewel',1);g.set(jx,top+4,'jewel',4);}
}
/* patte articulée : hanche -> genou -> cheville (épaisse) -> pied (fin, plus sombre) */
function leg(g,pts,m){thick(g,pts.slice(0,3),m,2);line(g,pts[2][0],pts[2][1],pts[3][0],pts[3][1],m,1);g.set(pts[1][0],pts[1][1],m,4);}
/* antenne coudée : long scape, coude, fouet terminé par une petite massue */
function antenna(g,s,x0,y0,ex,ey,tx,ty,m){thick(g,[[x0,y0],[ex,ey]],m,2);line(g,ex,ey,tx,ty,m,1);line(g,ex,ey+1,tx,ty+1,m,1);g.set(ex,ey,m,4);ell(g,tx+.5,ty+1,1.6,1.6,m,'sph');}
/* anneaux du gastre : bande de membrane claire, ombrée comme la boule qu'elle traverse */
function bands(g,m,mem,rows,thk){for(const yy of rows)for(let x=0;x<64;x++)for(let k=0;k<thk;k++){const i=(yy+k)*64+x;if(g.m[i]===m){const s=g.s[i];g.set(x,yy+k,mem,s<0?2:Math.max(0,s-(k===0?1:0)));}}
  for(const yy of rows)for(let x=0;x<64;x++){const y=yy+thk;if(g.mat(x,y)===m)g.tone(x,y,-1);}}

function queenGrid(frame){
  const g=new Grid(64,64),B='antQ',br=frame===1?1:0,lay=frame===2;
  /* pas d'ailes : comme une vraie reine après son vol nuptial (choix B de Diego, 19/12/2026) */
  /* 6 pattes courtes : la reine est lourde */
  for(const s of [-1,1]){const X=v=>32+v*s;
    leg(g,[[X(7),26],[X(13),21],[X(17),24],[X(19),28]],B);     /* avant : petites « mains » */
    leg(g,[[X(8),30],[X(15),33],[X(23),36],[X(27),39]],B);
    leg(g,[[X(7),33],[X(14),42],[X(25),54],[X(28),59]],B);
  }
  /* gastre énorme, rayé rouge / crème */
  const gy=47.5,rx=24+br*1.5,ry=15+br;          /* frame 1 : le gastre gonfle */
  ell(g,32,gy,rx,ry,B,'sph');
  bands(g,B,'qMem',[37,42,47,52,57],2);
  /* reflet brillant (cuticule lisse) */
  ell(g,21,41,3.4,1.6,B,5);g.set(18,43,B,5);
  if(lay){ell(g,32,59.5,4,3.4,'egg','sph');g.set(31,57,'egg',4);}
  /* pétiole : le nœud de la taille */
  ell(g,32,36,3.2,2.4,B,'sph');
  /* thorax un peu plus large, avec les deux cicatrices d'ailes : petites marques dorées cerclées de sombre */
  ell(g,32,29,9.5,6.2,B,'sph');
  for(const s of [-1,1]){const cx=32+s*5,cy=27;
    for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++)if(Math.abs(dx)+Math.abs(dy)<4)g.set(cx+dx,cy+dy,B,0);
    for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)g.set(cx+dx,cy+dy,'gold',dy<0?3:dy>0?1:2);
    g.set(cx-s,cy-1,'gold',4);}
  /* tête petite et ronde, joues roses */
  const hy=16;
  for(const s of [-1,1])antenna(g,s,32+s*4,hy-6,32+s*11,hy-12+br,32+s*19,hy-8+br,B);
  ell(g,32,hy,10.5,8.8,B,'sph');
  for(const ex of [-5,5]){
    ell(g,32+ex,hy,3.2,3.6,'white',0);
    rect(g,32+ex-(ex<0?0:1),hy,2,3,'ink',0);g.set(32+ex-(ex<0?0:1),hy,'white',0);
    /* cils de reine */
    const s=Math.sign(ex);g.set(32+ex+s*3,hy-3,'ink',0);g.set(32+ex+s*4,hy-4,'ink',0);g.set(32+ex+s*2,hy-4,'ink',0);
    g.set(32+ex+s*1,hy+4,'blush',0);g.set(32+ex+s*2,hy+4,'blush',0);
  }
  /* petites mandibules fermées et sourire */
  for(const s of [-1,1]){line(g,32+s*3,hy+7,32+s*2,hy+9,B,1);}
  g.set(31,hy+5,'mouth',0);g.set(32,hy+6,'mouth',0);g.set(33,hy+5,'mouth',0);
  /* petite couronne (diadème) */
  crown(g,32,1,13,3);
  return g;
}

function kingGrid(frame){
  const g=new Grid(64,64),B='antO',br=frame===1?1:0,open=frame===2;
  /* cape violette de roi : part des épaules, s'évase jusqu'au sol, ourlet doré */
  for(let y=24;y<63;y++){const t=(y-24)/38,hw=Math.round(13+t*17),wave=(y===62)?1:0;
    for(let x=32-hw;x<=32+hw;x++){if(wave&&((x>>2)&1))continue;
      const e=Math.abs(x-32)/hw;let s=e>.85?1:e>.6?2:3;if(x<32&&e>.25&&e<.5)s=4;
      if(((x-32+64)%7===0)&&y>30)s=Math.max(1,s-1);       /* plis */
      g.set(x,y,'viol',s);}
  }
  for(let x=0;x<64;x++){if(g.mat(x,61)==='viol')g.set(x,61,'gold',2);if(g.mat(x,60)==='viol')g.set(x,60,'gold',3);if(g.mat(x,62)==='viol')g.set(x,62,'gold',1);}
  /* 6 pattes, longues et fortes ; les pattes avant levées comme des poings */
  for(const s of [-1,1]){const X=v=>32+v*s;
    leg(g,[[X(8),26],[X(18),26-br],[X(22),17-br],[X(21),13-br]],B);
    leg(g,[[X(9),30],[X(20),34],[X(27),42],[X(30),46]],B);
    leg(g,[[X(8),34],[X(15),44],[X(17),55],[X(19),61]],B);
  }
  /* gastre rouge, plus mince que celui de la reine */
  ell(g,32,47,12+br*.5,11.5,'kingR','sph');
  for(const yy of [42,47,52])for(let x=0;x<64;x++)if(g.mat(x,yy)==='kingR')g.set(x,yy,'kingR',1);
  /* pétiole */
  ell(g,32,37,3.4,2.4,B,'sph');
  /* thorax en armure : plastron noir bordé d'or, pierre au centre */
  ell(g,32,31.5,10.5,6.6,'plast','sph');
  for(let x=0;x<64;x++)for(let y=24;y<40;y++){if(g.mat(x,y)!=='plast')continue;
    const no=k=>k!=='plast'&&k!=='gold';const edge=no(g.mat(x,y+1))||no(g.mat(x-1,y))||no(g.mat(x+1,y))||no(g.mat(x,y-1));if(edge)g.set(x,y,'gold',y<29?3:2);}
  g.set(31,33,'jewel',3);g.set(32,33,'jewel',4);g.set(31,34,'jewel',2);g.set(32,34,'jewel',1);
  g.set(27,30,'plast',4);g.set(28,29,'plast',4);
  /* grosse tête carrée */
  const hy=16;
  for(const s of [-1,1])antenna(g,s,32+s*7,hy-7,32+s*15,hy-12,32+s*22,hy-7+br,B);
  ell(g,32,hy,14,10.2,B,'sph');
  rect(g,20,hy+2,24,5,B,-1);for(let x=19;x<=44;x++)if(g.mat(x,hy+7)===B)g.tone(x,hy+7,-1);
  /* yeux plissés, gros sourcils noirs en V */
  for(const ex of [-6,6]){
    ell(g,32+ex,hy+1,3.4,3,'white',0);
    rect(g,32+ex-(ex<0?-1:2),hy+1,2,2,'ink',0);
  }
  for(let k=0;k<7;k++){g.set(22+k,hy-4+Math.floor(k/2),'ink',0);g.set(22+k,hy-3+Math.floor(k/2),'ink',0);
                       g.set(41-k,hy-4+Math.floor(k/2),'ink',0);g.set(41-k,hy-3+Math.floor(k/2),'ink',0);}
  /* grandes mandibules en faucille, pointes noires ; grand ouvertes pour cracher */
  const o=open?3:0;
  for(const s of [-1,1]){
    const P=[[32+s*7,hy+7],[32+s*(11+o),hy+10],[32+s*(10+o),hy+14],[32+s*(5+o),hy+16]];
    thick(g,P,B,4);line(g,P[1][0],P[1][1]+1,P[2][0],P[2][1]+1,B,1);line(g,P[2][0],P[2][1]+1,P[3][0],P[3][1]+1,B,1);
    g.set(P[3][0],P[3][1],'ink',0);g.set(P[3][0]+s,P[3][1],'ink',0);g.set(P[3][0],P[3][1]+1,'ink',0);
    g.set(32+s*(8+o),hy+15,'ink',0);   /* dent */
  }
  if(open){ell(g,32,hy+7.5,4.6,3,'dark',0);ell(g,32,hy+7.8,3,2,'flame',2);ell(g,32,hy+8,1.6,1.2,'flame',4);
    ell(g,32,hy+12.5,4,3,'flame',2);ell(g,32,hy+12,2.4,1.8,'flame',3);g.set(32,hy+11,'flame',4);}
  else{for(let x=29;x<=35;x++)g.set(x,hy+7,'mouth',0);g.set(29,hy+6,'mouth',0);g.set(35,hy+6,'mouth',0);}
  /* grande couronne */
  crown(g,32,0,22,5);
  return g;
}
function bossGrid(kind,frame){return kind==='q'?queenGrid(frame):kingGrid(frame);}
function eggGrid(){const g=new Grid(16,16);ell(g,8,8.5,4.6,5.8,'egg','sph');return g;}

/* ---------- projectiles ---------- */
function fireballGrid(f){
  const g=new Grid(20,20),r=rng(900+f),wob=[0,1,0,-1][f];
  for(let k=0;k<6;k++){const a=r()*6.28,d=5+r()*3;g.set(10+Math.cos(a)*d,10+Math.sin(a)*d,'flame',1);}
  ell(g,10+wob*.3,10,6.6+(f&1)*.4,6.6-(f&1)*.4,'flame',1);
  ell(g,10,10,5,5,'flame',2);ell(g,9.6,9.6,3.4,3.4,'flame',3);ell(g,9,9,1.8,1.8,'flame',4);
  return g;
}
/* laser de tourelle : segment horizontal 32 x 10 qui se répète (le vertical est la même chose tournée) */
function laserCanvas(f){
  return cv(32,10,x=>{
    const j=f?1:0;
    x.fillStyle='rgba(255,74,26,.28)';x.fillRect(0,0+j,32,10-2*j);
    x.fillStyle='#ff4a1a';x.fillRect(0,2+j,32,6-2*j);
    x.fillStyle='#ffb070';x.fillRect(0,3+j,32,4-2*j);
    x.fillStyle='#ffffff';x.fillRect(0,4,32,2);
    for(let i=0;i<32;i+=4){x.fillStyle='rgba(255,255,255,.7)';x.fillRect((i+f*2)%32,3,1,1);x.fillRect((i+2+f*2)%32,6,1,1);}
  });
}
/* =====================================================================
   DÉCOR
   ===================================================================== */
/* briques/dalles rectangulaires (raccord sans couture) */
function brickTile(seed,m,rows,opt){
  opt=opt||{};const g=new Grid(32,32),r=rng(seed),R=RAMP[m],b=opt.base!=null?opt.base:R.base,n=R.c.length;let y0=0;
  rows.forEach(row=>{
    const bricks=[];let x=row.off||0;row.w.forEach(w=>{bricks.push([x,w,r(),r()]);x+=w;});
    for(let y=y0;y<y0+row.h;y++)for(let xx=0;xx<32;xx++){
      let B=null,lx=0;for(const k of bricks){const d=((xx-k[0])%32+32)%32;if(d<k[1]){B=k;lx=d;break;}}
      const ly=y-y0,w=B[1],h=row.h;let s;
      if(ly===0||lx===0)s=opt.mortar!=null?opt.mortar:1;
      else{
        s=b;if(ly===1)s++;if(lx===1&&ly>1)s++;if(ly===h-1)s--;if(lx===w-1&&ly>1)s--;
        if(s===b){if(B[2]<.22)s--;else if(B[2]>.84)s++;}
        const hh=hash(xx+seed*7,y+seed*13);if(hh<(opt.speck||.03))s--;else if(hh>.985)s++;
        if(B[3]<.18&&lx>=w-3&&ly>=h-3)s=opt.mortar!=null?opt.mortar:1;   /* coin ébréché */
      }
      g.set(xx,y,m,clamp(s,0,n-1));
    }
    y0+=row.h;
  });
  return g;
}
/* pierres irrégulières (Voronoï avec raccord) */
function stoneTile(seed,m,count,opt){
  opt=opt||{};const g=new Grid(32,32),r=rng(seed),R=RAMP[m],b=opt.base!=null?opt.base:R.base,n=R.c.length;
  const pts=[];for(let i=0;i<count;i++)pts.push([r()*32,r()*32,r()]);
  for(let y=0;y<32;y++)for(let x=0;x<32;x++){
    let d1=1e9,d2=1e9,id=0;
    pts.forEach((p,k)=>{let dx=Math.abs(x+.5-p[0]),dy=Math.abs(y+.5-p[1]);dx=Math.min(dx,32-dx);dy=Math.min(dy,32-dy);const d=Math.hypot(dx,dy);if(d<d1){d2=d1;d1=d;id=k;}else if(d<d2)d2=d;});
    const p=pts[id],edge=d2-d1;let s;
    if(edge<1.15||(opt.joint&&(x===0||y===0)))s=opt.mortar!=null?opt.mortar:0;
    else{
      let dx=x+.5-p[0],dy=y+.5-p[1];if(dx>16)dx-=32;if(dx<-16)dx+=32;if(dy>16)dy-=32;if(dy<-16)dy+=32;
      const len=Math.hypot(dx,dy)||1,lit=-(dx*.6+dy*.8)/len;
      s=b;if(edge<2.6){if(lit>.25)s++;else if(lit<-.25)s--;}
      if(p[2]<.25)s--;else if(p[2]>.85)s++;
      const hh=hash(x+seed*31,y+seed*17);if(hh<.05)s--;else if(hh>.98)s++;
    }
    g.set(x,y,m,clamp(s,0,n-1));
  }
  return g;
}
function marbleTile(seed){
  const g=new Grid(32,32),r=rng(seed),m='fl';
  for(let y=0;y<32;y++)for(let x=0;x<32;x++){
    let s=3;
    if(x===0||y===0)s=1;else if(x===1||y===1)s=4;else if(x===31||y===31)s=2;
    else{const d=(x+y)/62;if(Math.abs(d-.32)<.06&&bay(x,y)<.55)s=4;if(Math.abs(d-.32)<.025)s=4;
      const hh=hash(x+seed*5,y+seed*9);if(hh<.03)s=2;}
    g.set(x,y,m,s);
  }
  /* veines du marbre */
  for(let v=0;v<2;v++){let x=r()*30+1,y=2,dx=(r()-.5)*1.4;for(let k=0;k<34;k++){const X=Math.floor(x),Y=Math.floor(y);if(X>1&&Y>1&&X<31&&Y<31)g.set(X,Y,'fl',v?2:5);x+=dx+(r()-.5);y+=.9;if(y>31)break;}}
  return g;
}
const FLOORS={
  d:v=>{const g=stoneTile(11+v*7,'fd',5,{mortar:1,joint:true});if(v===3){ell(g,9,22,1.6,1.2,'fd','sph');ell(g,22,9,1.2,1,'fd','sph');}if(v===2)for(let k=0;k<5;k++)g.set(20+k,24+(k&1),'moss',2+(k&1));return g;},
  o:v=>{const g=brickTile(21+v*5,'fo',[{h:16,off:v===1?8:0,w:[16,16]},{h:16,off:v===1?8:0,w:[16,16]}],{mortar:1});
        if(v===2){line(g,5,4,9,9,'fo',1);line(g,9,9,8,13,'fo',1);}if(v===3){rect(g,6,6,4,4,'fo',2);rect(g,7,7,2,2,'fo',5);rect(g,22,22,4,4,'fo',2);rect(g,23,23,2,2,'fo',5);}return g;},
  y:v=>{const g=brickTile(31+v*3,'fy',[{h:8,off:0,w:[16,16]},{h:8,off:8,w:[16,16]},{h:8,off:v===2?4:0,w:v===2?[12,20]:[16,16]},{h:8,off:8,w:[16,16]}],{mortar:1});
        if(v===3){g.set(12,12,'fy',5);g.set(13,12,'fy',4);g.set(24,27,'fy',5);}return g;},
  l:v=>{const g=marbleTile(41+v*11);if(v===3){rect(g,13,13,6,6,'fl',2);rect(g,14,14,4,4,'fl',4);rect(g,15,15,2,2,'fl',5);}return g;}
};
function wallFaceGrid(v,moss){
  const g=brickTile(51+v*13,'wall',[{h:8,off:0,w:[12,10,10]},{h:8,off:6,w:[10,12,10]},{h:8,off:v*3,w:[11,11,10]},{h:8,off:4,w:[10,10,12]}],{mortar:1,base:3,speck:.015});
  for(let x=0;x<32;x++){g.set(x,0,'wall',6);g.set(x,1,'wall',5);g.set(x,31,'wall',0);}
  for(let y=26;y<31;y++)for(let x=0;x<32;x++)g.tone(x,y,y>=29?-2:-1);   /* l'ombre monte du sol */
  if(moss){const r=rng(v+99);for(let k=0;k<9;k++){const x=Math.floor(r()*30),y=24+Math.floor(r()*6);g.set(x,y,'moss',1+Math.floor(r()*3));}}
  return g;
}
function wallTopGrid(v){return stoneTile(71+v*5,'wall',4,{base:3,mortar:1});}

/* coffre (bleu et orange de la légende -> bleu + bois/or) */
function chestGrid(open){
  const g=new Grid(32,32);
  const body=()=>{rect(g,4,16,24,12,'chB',-1);rect(g,4,26,24,2,'gold',-1);rect(g,7,16,2,12,'gold',-1);rect(g,23,16,2,12,'gold',-1);};
  if(!open){
    const xr=y=>y===7?[6,25]:y===8?[5,26]:[4,27];
    for(let y=7;y<16;y++){const [a,b]=xr(y);for(let x=a;x<=b;x++){
      const t=(y-7)/8;let s=t<.15?4:t<.35?3:t<.75?2:1;if(t>.3&&t<.5&&bay(x,y)<.5)s=3;
      const band=(x>=7&&x<=8)||(x>=23&&x<=24);g.set(x,y,band?'gold':'chL',band?Math.min(4,s):s);}}
    body();rect(g,4,15,24,1,'chB',1);
    rect(g,13,12,6,7,'gold',-1);g.set(15,14,'ink',0);g.set(16,14,'ink',0);g.set(15,15,'ink',0);g.set(16,15,'ink',0);g.set(15,16,'ink',0);g.set(16,16,'ink',0);
  }else{
    for(let y=2;y<10;y++){const a=y===2?6:4,b=y===2?25:27;for(let x=a;x<=b;x++){const band=(x>=7&&x<=8)||(x>=23&&x<=24);g.set(x,y,band?'gold':'chL',y<4?3:y<8?2:1);}}
    rect(g,5,4,22,5,'chB',1);rect(g,7,4,2,5,'gold',1);rect(g,23,4,2,5,'gold',1);
    rect(g,4,10,24,6,'dark',1);rect(g,4,10,24,2,'chB',1);
    [[10,13],[13,14],[16,13],[19,14],[21,13],[12,15],[18,15]].forEach(([x,y],k)=>g.set(x,y,'gold',k%3?3:4));
    body();rect(g,13,16,6,3,'gold',-1);
  }
  return g;
}
function potGrid(){
  const g=new Grid(32,32);
  ell(g,16,20.5,10.5,9.5,'clay','sph');
  rect(g,11,7,10,5,'clay',-1);
  ell(g,16,7.5,7.6,3.2,'clay',3);ell(g,16,7.5,6,2.2,'clay',2);
  ell(g,16,7.6,4.2,1.6,'ink',0);                        /* le point noir de la légende : l'ouverture */
  for(let x=7;x<26;x+=3){g.set(x,18,'clayD',1);g.set(x+1,17,'clayD',1);g.set(x+1,19,'clayD',1);}
  for(let x=6;x<27;x++){if(g.mat(x,15)==='clay')g.set(x,15,'clayD',2);}
  return g;
}
function turretGrid(){
  const g=new Grid(32,32);
  rect(g,2,3,28,20,'tur',-1);rect(g,2,23,28,6,'tur',1);rect(g,2,28,28,1,'tur',0);
  for(const [x,y] of [[4,5],[26,5],[4,20],[26,20]]){g.set(x,y,'stone',4);g.set(x+1,y,'stone',2);g.set(x,y+1,'stone',2);g.set(x+1,y+1,'stone',1);}
  for(let x=4;x<28;x+=4){g.set(x,25,'tur',3);g.set(x+1,25,'tur',2);}
  ell(g,16,13,10.5,9,'stone','sph');ell(g,16,13,8.6,7.2,'ink',0);ell(g,16,13.4,7.8,6.4,'scl','sph');
  for(let y=4;y<9;y++)for(let x=6;x<27;x++)if(g.mat(x,y)==='scl')g.set(x,y,'tur',y<7?4:3);   /* paupière : regard méchant */
  return g;
}
function irisCanvas(charge){
  const g=new Grid(9,9);ell(g,4.5,4.5,3.6,3.6,'redEye','sph');if(charge)for(let i=0;i<81;i++)if(g.m[i])g.s[i]=Math.min(4,g.s[i]+1);
  rect(g,4,4,2,2,'ink',0);g.set(3,3,'white',0);
  return render(g,{outline:false});
}
function torchCanvas(f){
  const g=new Grid(32,32);
  rect(g,14,18,4,7,'wood',-1);rect(g,12,17,8,2,'iron',-1);rect(g,13,24,6,2,'iron',-1);rect(g,15,26,2,3,'iron',1);
  const r=rng(500+f),sway=[0,1,0,-1][f];
  ell(g,16+sway*.5,11.5,3.8,6.4,'flame',1);ell(g,16+sway*.3,12.5,2.8,4.6,'flame',2);ell(g,16,14,1.9,3,'flame',3);ell(g,16,15,1,1.6,'flame',4);
  g.set(16+sway,4,'flame',1);g.set(15+Math.floor(r()*3),2+Math.floor(r()*2),'flame',2);
  return render(g);
}

/* ---------- nouvelles matières ---------- */
ramp('antQ', ['#3a0614','#7a1430','#b0284a','#d63f5c','#f2708a','#ffb8c8'],{base:3});   /* reine */
ramp('kingR',['#3a0808','#6e1010','#b02828','#d84040','#ff7a6a','#ffb8a8'],{base:3});   /* roi : ventre rouge */
ramp('qMem', ['#7a3a2a','#c8806a','#f0c0a0','#ffe2c8','#fff4e8']);                 /* reine : anneaux crème du gastre */
ramp('plast',['#07070c','#121219','#1f1f2b','#33334a','#56567a']);                       /* plastron noir */
ramp('egg',  ['#8a7a5a','#c8b890','#efe4c4','#fff8e4','#ffffff']);
ramp('doorR',['#3e0a0a','#6e1414','#9a1e1e','#b82a2a','#d84a3a','#f07a60'],{base:3});
ramp('viol', ['#1a0a2a','#331650','#4c2272','#6a34a0','#8e4cd0','#b45cf0','#dca8ff'],{base:2});
ramp('lilac',['#3a2858','#6a5096','#9a7cc8','#c9a8ec','#ecdcff']);
ramp('pit',  ['#050308','#0c0814','#1a1324','#2a2038']);
ramp('carpet',['#4a5a14','#7d9428','#a8c044','#d9ea7a','#eef6a8','#fbfde0'],{base:3});
ramp('blockG',['#123a0e','#24661a','#3c9a2c','#5fc24a','#8ee070','#c8f7a8'],{base:3});
ramp('blueB',['#0a1640','#16287a','#2a4fb0','#3f6fd6','#6f98f0','#b8d0ff'],{base:3});
ramp('orbO', ['#5a1e04','#a8420c','#e8701a','#ff9a3a','#ffc880','#fff0d0'],{base:3});
ramp('orbB', ['#0a1846','#18307e','#2a56c0','#4682ec','#8ab4ff','#dceaff'],{base:3});
ramp('void', ['#000000','#050407','#0c0910','#16121c']);
ramp('smoke',['#2a2630','#4a4552','#6e6878','#9a94a4','#c8c2d0'],{noOl:true});

/* escalier en colimaçon : 8 vraies marches en éventail autour d'un pilier, qui descendent dans le noir */
function stairsGrid(){
  const g=new Grid(32,32),N=8;
  for(let y=0;y<32;y++)for(let x=0;x<32;x++){
    const dx=x+.5-16,dy=y+.5-16,r=Math.hypot(dx,dy);if(r>15.6)continue;
    if(r>13.4){const lit=-(dx*LV[0]+dy*LV[1])/r;g.set(x,y,'pinkW',clamp(2+Math.round(lit*2.2),1,4));continue;}
    /* angle 0 = en haut, sens des aiguilles : la marche 0 est la plus haute */
    let a=Math.atan2(dx,-dy);if(a<0)a+=2*Math.PI;
    const t=a/(2*Math.PI)*N,k=Math.floor(t),fr=t-k;
    if(k>=N-1){g.set(x,y,'pit',fr<.25?2:r<6?1:0);continue;}        /* le trou : on descend */
    let s=clamp(5-Math.round(k*4.4/(N-2)),1,5);
    if(fr>.84)s=0;                                   /* contremarche : ombre franche */
    else if(fr>.72)s=Math.min(5,s+1);                /* nez de marche éclairé */
    if(r>12.4&&s>0)s=Math.max(1,s-1);                /* bord extérieur un peu plus sombre */
    g.set(x,y,k>=N-2?'pinkW':'pink',k>=N-2?clamp(s-1,0,4):s);
  }
  ell(g,16,16,4.2,4.2,'pink','sph');                  /* pilier central */
  ell(g,15,15,1.2,1.2,'pink',5);
  return g;
}

/* ---------- portes (version « h » : dans un mur horizontal ; la version « v » est la même transposée) ---------- */
function doorFrame(g){
  rect(g,0,0,32,4,'wall',-1);rect(g,0,0,5,32,'wall',-1);rect(g,27,0,5,32,'wall',-1);
  for(let x=0;x<32;x++){g.set(x,0,'wall',6);g.set(x,3,'wall',1);}
  for(let y=4;y<32;y+=7){g.set(0,y,'wall',2);g.set(31,y,'wall',2);for(let x=0;x<5;x++)g.set(x,y,'wall',2);for(let x=27;x<32;x++)g.set(x,y,'wall',2);}
  for(let y=4;y<32;y++){g.set(4,y,'wall',1);g.set(27,y,'wall',5);}
}
function redPanel(g){
  for(let y=4;y<32;y++)for(let x=5;x<27;x++){
    let s=3;if((x-5)%6===5)s=1;else if((x-5)%6===0)s=4;
    if(y===4)s=5;if(y>=30)s=Math.min(s,2);
    if(hash(x*3,y*7)<.05)s=Math.max(1,s-1);
    g.set(x,y,'doorR',s);
  }
  for(const [x,y] of [[6,6],[24,6],[6,27],[24,27]]){g.set(x,y,'gold',4);g.set(x+1,y,'gold',2);g.set(x,y+1,'gold',2);g.set(x+1,y+1,'gold',1);}
}
function doorRedGrid(){
  const g=new Grid(32,32);doorFrame(g);redPanel(g);
  /* trait noir : barre de fer en travers */
  for(let x=5;x<27;x++){g.set(x,14,'iron',3);g.set(x,15,'iron',1);g.set(x,16,'iron',1);g.set(x,17,'iron',0);}
  for(const x of [7,24]){g.set(x,15,'iron',3);}
  /* petite serrure dorée */
  rect(g,13,12,6,8,'gold',-1);g.set(15,14,'ink',0);g.set(16,14,'ink',0);g.set(15,15,'ink',0);g.set(16,15,'ink',0);g.set(15,16,'ink',0);g.set(16,16,'ink',0);g.set(15,17,'ink',0);g.set(16,17,'ink',0);
  return g;
}
function doorBigGrid(){
  /* porte à GRANDE clé (décision de Diego du 19/12) : porte ROUGE avec un GROS PAVÉ NOIR massif au centre,
     liseré doré, grande serrure dorée ; la porte à petite clé n'a qu'un trait noir fin et une petite serrure */
  const g=new Grid(32,32);doorFrame(g);redPanel(g);
  /* pavé noir qui couvre le centre */
  rect(g,7,7,18,22,'plast',-1);
  for(let x=7;x<25;x++){g.set(x,7,'plast',4);g.set(x,28,'plast',0);}for(let y=7;y<29;y++){g.set(7,y,'plast',3);g.set(24,y,'plast',0);}
  /* liseré doré à l'intérieur du pavé */
  for(let x=9;x<23;x++){g.set(x,9,'gold',3);g.set(x,26,'gold',1);}for(let y=9;y<27;y++){g.set(9,y,'gold',3);g.set(22,y,'gold',1);}
  /* grande serrure dorée */
  ell(g,16,15,4.2,4.2,'gold','sph');rect(g,13,16,6,7,'gold',2);rect(g,13,22,6,1,'gold',1);rect(g,13,16,1,7,'gold',3);
  ell(g,16,15,1.6,1.6,'ink',0);rect(g,15,16,2,5,'ink',0);
  /* ferrures dorées dans les coins du pavé */
  for(const [x,y] of [[11,11],[20,11],[11,24],[20,24]]){g.set(x,y,'gold',4);g.set(x+1,y,'gold',2);g.set(x,y+1,'gold',2);}
  return g;
}
/* porte violette qui se referme : 0 = ouverte, 1 = à moitié, 2 = fermée */
function doorVioletGrid(st){
  const g=new Grid(32,32);doorFrame(g);
  for(let x=5;x<27;x++){g.set(x,4,'viol',6);g.set(x,5,'viol',2);}
  if(st===0){for(let x=5;x<27;x++){g.set(x,6,'viol',0);}return g;}
  const bot=st===1?17:31;
  for(let y=6;y<=bot;y++)for(let x=5;x<27;x++){
    let s=3;if(x===5||x===26)s=5;else if((x-5)%5===0)s=1;else if((x-5)%5===1)s=4;
    if(y===bot)s=1;if(y===bot-1)s=2;
    g.set(x,y,'viol',s);
  }
  /* losange lumineux au centre */
  const cy=st===1?11:18;
  for(let k=0;k<4;k++){g.set(16-k,cy-3+k,'viol',6);g.set(15+k,cy-3+k,'viol',6);g.set(16-k,cy+3-k,'viol',5);g.set(15+k,cy+3-k,'viol',5);}
  return g;
}
/* échelle violet clair qui descend dans un trou */
function ladderGrid(){
  const g=new Grid(32,32);
  rect(g,3,2,26,28,'stone',-1);
  for(let y=5;y<27;y++)for(let x=6;x<26;x++)g.set(x,y,'pit',y<9?2:y<16?1:0);
  for(let x=6;x<26;x++){g.set(x,5,'pit',3);}
  for(const rx of [9,21]){for(let y=0;y<30;y++){const s=y<5?4:y<12?3:y<20?2:1;g.set(rx,y,'lilac',s);g.set(rx+1,y,'lilac',Math.max(0,s-1));}}
  for(let ry=2;ry<28;ry+=5){const s=ry<6?4:ry<13?3:ry<20?2:1;for(let x=11;x<21;x++){g.set(x,ry,'lilac',s);g.set(x,ry+1,'lilac',Math.max(0,s-2));}}
  return g;
}
/* tapis jaune-vert : bande verticale qui se raccorde ; end = franges en bas */
function carpetGrid(end){
  const g=new Grid(32,32);
  for(let y=0;y<32;y++)for(let x=2;x<30;x++){
    let s=3;
    if(x<4||x>27)s=x===2||x===29?1:2;
    else if(x===4||x===27)s=5;
    else{
      const cy=((y+8)%16)-8,cx=x-16,d=Math.abs(cx)+Math.abs(cy);
      if(d===7||d===6)s=2;else if(d<3)s=4;else if(d===3)s=2;
      if(s===3&&((x+y)&1)&&bay(x,y)<.3)s=4;
    }
    g.set(x,y,'carpet',s);
  }
  if(end){for(let y=24;y<32;y++)for(let x=2;x<30;x++)g.m[y*32+x]=null;
    for(let x=2;x<30;x++){g.set(x,24,'carpet',1);g.set(x,25,'carpet',2);if(x%2===0){for(let y=26;y<30+(x%4?0:1);y++)g.set(x,y,'carpet',y>27?5:4);}}}
  return g;
}
/* entrée du palais : arche de pierre et seuil noir */
function entranceGrid(){
  const g=new Grid(32,32);
  rect(g,0,0,32,32,'stone',-1);
  for(let y=0;y<32;y+=8)for(let x=0;x<32;x++)g.set(x,y,'stone',1);
  for(let y=0;y<32;y++){const o=(Math.floor(y/8)%2)*8;for(let x=o;x<32;x+=16)g.set(x,y,'stone',1);}
  ell(g,16,13,11.5,10,'stone',4);ell(g,16,13,10,8.6,'stone',2);
  for(let y=4;y<32;y++)for(let x=6;x<26;x++){const dx=(x+.5-16)/10,dy=(y+.5-13)/8.6;if(y>=13||dx*dx+dy*dy<=1)g.set(x,y,'void',y<10?0:y<20?1:2);}
  rect(g,4,28,24,4,'stone',-1);for(let x=4;x<28;x++){g.set(x,28,'stone',4);g.set(x,31,'stone',1);}
  return g;
}
/* bloc vert à pousser : pierre taillée, sans œil (≠ tourelle) */
function pushBlockGrid(){
  const g=new Grid(32,32);
  rect(g,2,2,28,22,'blockG',-1);rect(g,2,24,28,6,'blockG',1);
  for(let x=2;x<30;x++){g.set(x,24,'blockG',2);g.set(x,29,'blockG',0);}
  rect(g,8,7,16,12,'blockG',2);rect(g,9,8,14,10,'blockG',3);
  for(let x=8;x<24;x++){g.set(x,7,'blockG',1);g.set(x,18,'blockG',4);}for(let y=7;y<19;y++){g.set(8,y,'blockG',1);g.set(23,y,'blockG',4);}
  /* flèches gravées : on peut le pousser */
  for(const [x,y,dx] of [[11,12,-1],[20,12,1]]){g.set(x,y,'blockG',1);g.set(x,y+1,'blockG',1);g.set(x-dx,y-1,'blockG',1);g.set(x-dx,y+2,'blockG',1);}
  for(let x=26;x<30;x+=2)g.set(x,27,'blockG',2);for(let x=3;x<7;x+=2)g.set(x,27,'blockG',2);
  return g;
}
/* blocs bleus : sortis (hauts) ou rentrés (au ras du sol) */
function blueBlockGrid(up){
  const g=new Grid(32,32);
  if(up){
    rect(g,2,1,28,20,'blueB',-1);rect(g,2,21,28,9,'blueB',1);
    for(let x=2;x<30;x++){g.set(x,21,'blueB',2);g.set(x,29,'blueB',0);if(x%6===4)for(let y=22;y<29;y++)g.set(x,y,'blueB',0);}
    rect(g,10,6,12,10,'blueB',2);rect(g,11,7,10,8,'blueB',4);rect(g,13,9,6,4,'blueB',5);
  }else{
    for(let y=3;y<29;y++)for(let x=3;x<29;x++){let s=2;if(x===3||y===3)s=0;else if(x===28||y===28)s=4;else if(bay(x,y)<.25)s=1;g.set(x,y,'blueB',s);}
    rect(g,12,12,8,8,'blueB',1);rect(g,13,13,6,6,'blueB',3);
  }
  return g;
}
/* orbe « pokéball » : orange et bleu, trait noir, bouton blanc. st 0 = orange en haut, 1 = bleu en haut */
function orbGrid(st){
  const g=new Grid(32,32);
  rect(g,7,22,18,7,'stone',-1);for(let x=7;x<25;x++){g.set(x,22,'stone',4);g.set(x,28,'stone',0);}
  rect(g,5,28,22,3,'stone',1);
  const top=st?'orbB':'orbO',bot=st?'orbO':'orbB';
  for(let y=2;y<24;y++)for(let x=5;x<27;x++){
    const nx=(x+.5-16)/10,ny=(y+.5-12.5)/10,d=nx*nx+ny*ny;if(d>1)continue;
    const nz=Math.sqrt(1-d),l=nx*LV[0]+ny*LV[1]+nz*LV[2],m=y<12?top:bot;
    g.set(x,y,m,sphereIdx(l,6,x,y,1));
  }
  for(let x=5;x<27;x++){if(g.mat(x,12))g.set(x,12,'ink',0);if(g.mat(x,13))g.set(x,13,'ink',0);}
  ell(g,16,12.5,3.6,3.6,'ink',0);ell(g,16,12.5,2.2,2.2,'scl','sph');
  return g;
}
/* passage secret : mur presque normal, une fine fissure en zigzag */
function secretWallGrid(){
  const g=wallFaceGrid(1,false);
  const P=[[17,6],[15,10],[17,13],[14,17],[16,21],[13,25]];
  for(let i=0;i<P.length-1;i++)line(g,P[i][0],P[i][1],P[i+1][0],P[i+1][1],'wall',0);
  for(let i=0;i<P.length-1;i++)line(g,P[i][0]+1,P[i][1],P[i+1][0]+1,P[i+1][1],'wall',5);
  g.set(15,10,'wall',0);g.set(18,13,'wall',0);
  return g;
}
/* gravats (après la bombe) : posés sur le sol, fond transparent */
function rubbleGrid(){
  const g=new Grid(32,32),r=rng(77);
  const rocks=[[8,22,4.2,3.2],[20,24,5,3.6],[14,14,3.6,2.8],[25,14,3,2.4],[6,10,2.6,2],[18,7,2.4,1.8],[27,25,2,1.6]];
  rocks.forEach(([x,y,a,b])=>ell(g,x,y,a,b,'wall','sph'));
  for(let k=0;k<14;k++){g.set(3+r()*26,4+r()*25,'wall',2+Math.floor(r()*3));}
  return g;
}

/* =====================================================================
   OBJETS ET ICÔNES : grille 16 x 16 (affichés à 16 px au sol, × 2 dans le HUD)
   ===================================================================== */
ramp('heart', ['#4a0610','#9a1822','#e23b3b','#ff6e6a','#ffc6be'],{base:2});
ramp('heartE',['#2a1622','#4e2a3a','#6e4052','#94627a'],{base:2});
ramp('bombK', ['#04050a','#0e1226','#1c2446','#34406e','#7484c0']);
ramp('potG',  ['#0a4018','#1a8030','#4be06a','#8af59a','#e0ffe6'],{base:2});
ramp('glass', ['#5a6a80','#8ea2bc','#c4d4e8','#eef4ff']);
ramp('leather',['#2e1406','#5a2a0e','#8a4a1e','#b86a2e','#e09a58']);
ramp('feather',['#5a0a0a','#a81c1c','#e0302a','#ff7a5a']);
ramp('wing', ['#8090a8','#c0ccdc','#eef2f8','#ffffff']);

const HEART=[
'................',
'................',
'..aaaa....aaaa..',
'.aaaaaa..aaaaaa.',
'.aaaaaaaaaaaaaa.',
'.aaaaaaaaaaaaaa.',
'.aaaaaaaaaaaaaa.',
'..aaaaaaaaaaaa..',
'...aaaaaaaaaa...',
'....aaaaaaaa....',
'.....aaaaaa.....',
'......aaaa......',
'.......aa.......',
'................',
'................',
'................'];
/* kind : full / half / empty / container (cœur entier, bord d'or) / piece (morceau : un quart, bords d'or) */
function heartGrid(kind){
  const g=new Grid(16,16);
  for(let y=0;y<16;y++)for(let x=0;x<16;x++){
    if(HEART[y][x]!=='a')continue;
    let m='heart';
    if(kind==='empty'||(kind==='half'&&x>=8)||(kind==='piece'&&!(x<8&&y<8)))m='heartE';
    /* reflet rond sur le lobe gauche, ombre en bas à droite */
    const hl=Math.hypot(x+.5-4.6,y+.5-4.6);
    let t=2;if(hl<1.3)t=4;else if(hl<2.6)t=3;
    const sd=(x-7.5)*.55+(y-7)*.8;if(sd>4.2)t=1;if(sd>6.2)t=0;
    if(m==='heartE')t=clamp(t-1,1,3);
    g.set(x,y,m,t);
  }
  const edge=(x,y)=>!g.mat(x-1,y)||!g.mat(x+1,y)||!g.mat(x,y-1)||!g.mat(x,y+1);
  if(kind==='piece')for(let y=0;y<8;y++)for(let x=0;x<8;x++){if(g.mat(x,y)==='heart'&&(x===7||y===7))g.set(x,y,'gold',3);}
  if(kind==='container'){
    const E=[];for(let y=0;y<16;y++)for(let x=0;x<16;x++)if(g.mat(x,y)&&edge(x,y))E.push([x,y]);
    E.forEach(([x,y])=>g.set(x,y,'gold',(x<8&&y<6)?4:2));
  }
  return g;
}
const IL={G:['gold',-1],g:['gold',1],Y:['gold',4],k:['ink',0],K:['plast',-1],w:['white',0],
  j:['jewel',-1],J:['jewel',4],d:['jewel',1],b:['wood',-1],B:['wood',3],s:['blade',-1],S:['blade',4],
  f:['feather',-1],l:['leather',-1],L:['leather',4],v:['wing',-1],c:['scl',1]};
const KEY=[
'................',
'.....GGGG.......',
'....GYYYGG......',
'...GY....gG.....',
'...GY....gG.....',
'...GG....gG.....',
'....GGggGG......',
'......GG........',
'......GG........',
'......GGGG......',
'......GGg.......',
'......GG........',
'......GGGGg.....',
'......GGgg......',
'.......g........',
'................'];
const BIGKEY=[
'.....GGGGG......',
'....GKKKKKG.....',
'...GKK...KKG....',
'...GK.....KG....',
'...GKK...KKg....',
'....gKKKKKg.....',
'.....gjjjg......',
'......GGG.......',
'......GYG.......',
'......GYGGGGG...',
'......GYGGgGg...',
'......GYG.......',
'......GYGGGG....',
'......GYGGgg....',
'......GGG.......',
'.......g........'];
const JEWEL=[
'................',
'.....GGGGGG.....',
'....GJJJJJjG....',
'...GJJJJJjjjG...',
'...GJJJJjjjjG...',
'...GjjJjjjjdG...',
'....GjjjjjdG....',
'.....GjjjdG.....',
'......GddG......',
'.....GG..GG.....',
'....G......G....',
'....G......g....',
'....G......g....',
'.....g....g.....',
'......gggg......',
'................'];
const ARROW=[
'................',
'................',
'................',
'................',
'.ff.........s...',
'..ff........Ss..',
'..fff.......SSs.',
'.bbbbBBBBBBBBSSs',
'..fff.......SSs.',
'..ff........Ss..',
'.ff.........s...',
'................',
'................',
'................',
'................',
'................'];
const BOOTS=[
'................',
'.....YYYYG......',
'....vlLLLl......',
'...vvlLlll......',
'..vvvlLlll......',
'...vvlLlll......',
'.....lLlll......',
'.....lLllll.....',
'.....lLlllll....',
'.....lllllllll..',
'.....llllllllll.',
'.....LLLLLLLLLl.',
'.....kkkkkkkkkk.',
'................',
'................',
'................'];
function keyGrid(){const g=new Grid(16,16);paint(g,0,0,KEY,IL);return g;}
function bigKeyGrid(){const g=new Grid(16,16);paint(g,0,0,BIGKEY,IL);return g;}
function jewelGrid(){const g=new Grid(16,16);paint(g,0,0,JEWEL,IL);g.set(6,3,'white',0);return g;}
function arrowGrid(){const g=new Grid(16,16);paint(g,0,0,ARROW,IL);return g;}
function bootsGrid(){const g=new Grid(16,16);paint(g,0,0,BOOTS,IL);return g;}
function coinGrid(f){
  const g=new Grid(16,16),w=[5.6,4,1.4,4][f];
  if(f===2){rect(g,7,2,2,12,'gold',-1);g.set(7,3,'gold',4);return g;}
  ell(g,8,8,w,6.4,'gold','sph');
  ell(g,8,8,w*.55,4,'gold',f===1||f===3?1:2);
  if(f===0){for(let y=6;y<11;y++)g.set(8,y,'gold',4);g.set(7,6,'gold',4);}
  return g;
}
function bombGrid(f){
  const g=new Grid(16,16);
  ell(g,7.5,9.5,5.8,5.8,'bombK','sph');
  rect(g,6,2,4,2,'iron',-1);g.set(6,2,'iron',3);
  line(g,9,2,11,1,'wood',3);g.set(12,1,'wood',2);
  if(f){g.set(13,0,'flame',3);g.set(12,0,'flame',4);g.set(14,1,'flame',2);g.set(13,1,'flame',4);}
  else{g.set(13,0,'flame',4);g.set(13,1,'flame',2);}
  return g;
}
function bowGrid(){
  const g=new Grid(16,16);
  for(let y=0;y<16;y++)for(let x=0;x<16;x++){
    const d=((x+.5-12)/9)**2+((y+.5-8)/7.4)**2;
    if(d<=1&&d>.62&&x<12)g.set(x,y,'wood',-1);
  }
  for(let y=1;y<15;y++)g.set(12,y,'scl',1);
  rect(g,3,6,2,4,'leather',3);
  return g;
}
function potionGrid(){
  const g=new Grid(16,16);
  ell(g,8,10.5,5.6,4.8,'glass',2);
  for(let y=0;y<16;y++)for(let x=0;x<16;x++){if(g.mat(x,y)==='glass'&&y>=8){const nx=(x+.5-8)/5.6,ny=(y+.5-10.5)/4.8,d=nx*nx+ny*ny,nz=Math.sqrt(Math.max(0,1-d));g.set(x,y,'potG',sphereIdx(nx*LV[0]+ny*LV[1]+nz*LV[2],5,x,y,1));}}
  rect(g,6,3,4,3,'glass',-1);rect(g,6,1,4,2,'wood',-1);g.set(6,1,'wood',3);
  g.set(5,8,'white',0);g.set(4,9,'white',0);g.set(5,9,'glass',3);
  return g;
}
/* explosion de bombe : 6 images 48 x 48 */
function explosionGrid(f){
  const g=new Grid(48,48),r=rng(321);
  const R=[7,13,17,19,19,18][f];
  /* une boule centrale et 7 bouffées autour */
  const B=[[0,0,.62]];for(let k=0;k<7;k++){const a=k*.9+r()*.5,d=.42+r()*.12;B.push([Math.cos(a)*d,Math.sin(a)*d,.36+r()*.12]);}
  for(let y=0;y<48;y++)for(let x=0;x<48;x++){
    const dx=x+.5-24,dy=y+.5-24;let inn=false,best=9;
    for(const [bx,by,br] of B){const q=Math.hypot(dx-bx*R,dy-by*R)/(br*R);if(q<=1){inn=true;best=Math.min(best,q);}}
    if(!inn)continue;
    const q=Math.hypot(dx,dy)/R,lit=(-dx-dy)/R;
    if(f<=2){let t=q<.3?4:q<.6?3:q<.85?2:1;if(best>.8)t=Math.max(1,t-1);if(f===0)t=Math.min(4,t+1);g.set(x,y,'flame',t);}
    else if(f===3){if(q<.35)g.set(x,y,'flame',3);else if(q<.65)g.set(x,y,'flame',bay(x,y)<.5?2:1);else g.set(x,y,'smoke',lit>.2?3:2);}
    else{const keep=f===4?.8:.45;if(bay(x,y)>keep||q<(f===4?.35:.55))continue;g.set(x,y,'smoke',best>.8?1:lit>.15?3:2);}
  }
  if(f>=1&&f<=3)for(let k=0;k<10;k++){const a=r()*6.28,d=R*(1.05+r()*.35);g.set(24+Math.cos(a)*d,24+Math.sin(a)*d,f===3?'smoke':'flame',f===3?2:3);}
  return g;
}

/* point de sauvegarde : sceau de pierre rond posé au sol, vu de dessus (on marche dessus).
   Dalle d'ardoise bleu-vert au bord biseauté, anneau doré, 4 runes, gemme en losange au centre.
   on = point de reprise actuel (gemme et runes cyan vif) ; off = autre point (même dessin, éteint). */
ramp('slab', ['#0c1a22','#14303a','#1d4450','#265a66','#3a7a86','#5a9ca6'],{base:2});
ramp('rune', ['#0b2a33','#14606e','#22a8c0','#6fe4f4','#e4fdff'],{base:2,detail:true});
ramp('runeOff',['#0e1c22','#16323a','#21505a','#336e78','#5a949c'],{base:2,detail:true});
function saveGrid(on){
  const g=new Grid(32,32),R=on?'rune':'runeOff',cx=15.5,cy=15.5;
  for(let y=0;y<32;y++)for(let x=0;x<32;x++){
    const dx=x-cx,dy=y-cy,d=Math.hypot(dx,dy);if(d>14.2)continue;
    const lit=(-dx-dy)/(d||1);           /* lumière en haut à gauche */
    if(d>12.6)g.set(x,y,'stone',lit>.35?4:lit>-.35?3:1);           /* biseau de pierre */
    else if(d>11.4)g.set(x,y,'stone',lit>0?2:1);                   /* gorge sombre */
    else if(d>9.6)g.set(x,y,'gold',Math.max(0,(lit>.5?4:lit>-.2?3:lit>-.7?2:1)-(on?0:1))); /* anneau doré (plus terne éteint) */
    else g.set(x,y,'slab',bay(x,y)<.18?1:(lit>.6&&d>7?3:2));       /* ardoise */
  }
  /* 4 runes (haut, droite, bas, gauche) : petits signes de 3 x 3, comme gravés dans l'ardoise */
  const RUNES=[['x.x','.x.','x.x'],['xx.','.xx','xx.'],['.x.','xxx','.x.'],['.xx','xx.','.xx']];
  [[14,4],[24,14],[14,24],[4,14]].forEach(([rx,ry],i)=>RUNES[i].forEach((r,j)=>{for(let k=0;k<3;k++)if(r[k]==='x')g.set(rx+k,ry+j,R,on?3:2);}));
  /* gemme centrale en losange, facettes éclairées en haut à gauche */
  for(let y=-6;y<=6;y++)for(let x=-5;x<=5;x++){
    const a=Math.abs(x)/5+Math.abs(y)/6;if(a>1)continue;
    let s=a>.82?0:(x<=0&&y<=0)?(on?4:3):(x>0&&y>0)?1:2;
    if(a>.82)s=(x<=0&&y<=0)?2:0;
    g.set(16+x,16+y,R,s);
  }
  g.set(14,13,R,4);g.set(15,12,R,4);if(on){g.set(14,12,'white',0);g.set(18,19,R,3);}
  return g;
}
/* =====================================================================
   L-1, LE ROBOT DU DOCTEUR L : 32 x 32 (artiste, 20/12/2026)
   D'après le dessin de la famille (docs/palais-2/heros-robot.jpg), jamais d'après un jeu existant :
   armure bleu roi, casque pointu EN MARCHES D'ESCALIER, grand visage orange carré, œil noir à pupille
   blanche, bouche noire, col et ceinture bleu clair (le « T » du dessin), une main ouverte (pouce + doigts
   écartés), un GROS bras-canon à anneaux et bouche ronde (lueur verte), grosses bottes en escalier.
   Mêmes poses que Bonnet-Vert (stand, walk, hold, hurt, dead) + shoot[d] (le canon vient de tirer).
   Face : main à gauche de l'écran, canon à droite ; dos : l'inverse ; profil : canon devant, main derrière.
   ===================================================================== */
const L1L={B:['l1B',-1],b:['l1B',1],n:['l1B',0],V:['l1B',4],v:['l1B',3],D:['l1D',-1],d:['l1D',0],
  L:['l1L',-1],l:['l1L',3],F:['l1F',3],f:['l1F',4],o:['l1F',2],k:['ink',0],w:['white',0],G:['l1G',4],g:['l1G',3],h:['l1G',2]};
/* tête de face (20 de large, posée en x=6) : marches du casque, cadre bleu, écran orange */
const L1_HEAD_D=[
'.........VB.........',
'.........vB.........',
'.......VvBBBBB......',
'.......vBBBBBb......',
'.....VvBBBBBBBBb....',
'.....vBBBBBBBBBbb...',
'.VvvvBBBBBBBBBBBBBb.',
'VBBBBBBBBBBBBBBBBBBb',
'BBfffffffffffffffFBb',
'BBfFkkkFFFFFFkkkFFBb',
'BBFFkwkFFFFFFkwkFFBb',
'BBFFkkkFFFFFFkkkFoBb',
'BBFFFFFFFFFFFFFFFoBb',
'BBFFFFFFkkkkFFFFFoBb',
'BBFFFFFFFFFFFFFFFoBb',
'BBooooooooooooooooBb',
'.bBBBBBBBBBBBBBBBbb.'];
/* tête de dos : même silhouette, arête claire au milieu, deux fentes d'aération */
const L1_HEAD_U=[
'.........VB.........',
'.........vB.........',
'.......VvBVBBB......',
'.......vBBVBBb......',
'.....VvBBBVBBBBb....',
'.....vBBBBVBBBBbb...',
'.VvvvBBBBBVBBBBBBBb.',
'VBBBBBBBBBVBBBBBBBBb',
'BBBBBBBBBBVBBBBBBBBb',
'BBBBBBBBBBVBBBBBBBBb',
'BBBdddBBBBVBBBBdddBb',
'BBBBBBBBBBVBBBBBBBBb',
'BBBdddBBBBVBBBBdddBb',
'BBBBBBBBBBVBBBBBBBBb',
'BBBBBBBBBBVBBBBBBBBb',
'BBBBBBBBBBBBBBBBBBbb',
'.bBBBBBBBBBBBBBBBbb.'];
/* tête de profil droit (18 de large, posée en x=6) : l'œil et la bouche tout devant, l'encoche bleue du dessin */
const L1_HEAD_R=[
'........VB........',
'........vB........',
'......VvBBBB......',
'......vBBBBb......',
'....VvBBBBBBBb....',
'....vBBBBBBBBbb...',
'.VvvBBBBBBBBBBBBb.',
'VBBBBBBBBBBBBBBBBb',
'BfffffffffffBBBfBb',
'BfFFFFFFFFFFFBkkkb',
'BFFFFFFFFFFFFFkwkb',
'BFFFFFFFFFFFFFkkkb',
'BFFFFFFFFFFFFFFFob',
'BFFFFFFFFFFFFFkkob',
'BFFFFFFFFFFFFkkFob',
'BBooooooooooooooBb',
'.bBBBBBBBBBBBBBBb.'];
/* buste de face / de dos (16 de large, posé en x=8) : col bleu clair, bande du « T », ceinture */
const L1_BODY_D=[
'llLLLLLLLLLLLLLL',
'BBBBBBBlLBBBBBBb',
'BBBBBBBlLBBBBBBb',
'BBBBBBBlLBBBBBBb',
'BBBBBBBLLBBBBBBb',
'BBBBBBBBBBBBBBbb',
'lLLLLLLGgLLLLLLL'];
const L1_BODY_U=[
'llLLLLLLLLLLLLLL',
'BBBBdddddddBBBBb',
'BBBBdgBBBBdBBBBb',
'BBBBdBBBBBdBBBBb',
'BBBBdddddddBBBBb',
'BBBBBBBBBBBBBBbb',
'lLLLLLLLLLLLLLLL'];
/* profil : buste plus étroit (12 de large, posé en x=10) */
const L1_BODY_R=[
'llLLLLLLLLLL',
'BBBBBBBBlLBb',
'BBBBBBBBlLBb',
'BBBBBBBBLLBb',
'BBBBBBBBLLBb',
'BBBBBBBBBBbb',
'lLLLLLLLLGgL'];
/* bras à la main ouverte, pendant (7 x 11, posé en x=1, y=17) : pouce écarté, 3 doigts */
const L1_HAND=[
'....VBB',
'...vBBB',
'...BBBb',
'...BBBb',
'...lLL.',
'..BBBBb',
'BBBBBBb',
'.B.B.Bb',
'.B.B.B.',
'.b.B.b.',
'...b...'];
/* bras-canon pendant (8 x 14, posé en x=24, y=17) : épaulière, avant-bras, GROS bloc-canon à 2 anneaux, bouche ronde qui luit */
const L1_CANNON=[
'.VBBBb..',
'VvBBBBb.',
'.bDDDd..',
'..BBBb..',
'VVBBBBBb',
'BlLLLLLb',
'BVvBBBBb',
'BVBBBBBb',
'BVBBBBBb',
'BlLLLLLb',
'BVBBBBBb',
'DDDDDDDd',
'DddGGddd',
'.ddhhdd.'];
/* bras-canon pointé vers toi (tir de face, 8 x 9, posé en x=23, y=16) : on voit la bouche ronde */
const L1_CANNON_AIM=[
'.VBBBBb.',
'VvLLLLBb',
'BLDDDDLb',
'BLDgGDLb',
'BLDGGDLb',
'BLDhgDLb',
'BLDDDDLb',
'bbLLLLbb',
'.bbbbbb.'];
/* bras-canon levé vers le haut (tir de dos, 6 x 15, posé en x=2, y=4) */
const L1_CANNON_UP=[
'.dddd.',
'dhGGgd',
'DDDDDd',
'BVBBBb',
'lLLLLL',
'BVBBBb',
'BVBBBb',
'lLLLLL',
'BVBBBb',
'BVBBBb',
'.BBBb.',
'.BBBb.',
'.BBBb.',
'VBBBBb',
'vBBBBb'];
/* bras-canon tendu de profil (13 x 6, posé en x=18, y=17) */
const L1_CANNON_R=[
'VBBB.........',
'BBBBBVVVVVVVD',
'BBBBlBBlBBBDd',
'BBBBlBBlBBBdG',
'bBBBlBBlBBBDd',
'.bbbbbbbbbbbD'];
/* main ouverte de profil, derrière (7 x 8, posée en x=2, y=17) : doigts vers l'arrière, comme le dessin */
const L1_HAND_R=[
'.....VB',
'B...BBB',
'.B.BBBb',
'BBBBBBb',
'.BBBBb.',
'BBBBb..',
'.B.b...',
'B......'];
function l1Boot(g,x,y,far){paint(g,x,y,far?['.bbbbb.','bbbbbbb','bbbbbbb','nnnnnnn']:['.VBBBb.','VBBBBBb','BBBBBBb','nnnnnnn'],L1L);}
function l1FrontGrid(dir,frame,opt){
  opt=opt||{};
  const g=new Grid(32,32),st=frame<0,f=st?0:frame,b=st?0:WALK_BOB[f],lift=opt.lift||(st?[0,0]:WALK_LIFT[f]);
  const sw=st?0:(f===0?1:f===2?-1:0),back=dir==='u',up=opt.up||0;
  /* jambes et grosses bottes en escalier */
  (back&&(lift[0]||lift[1])?[[10,lift[1]],[18,lift[0]]]:[[10,lift[0]],[18,lift[1]]]).forEach(([x,l])=>{
    const bt=27-l;rect(g,x,24,4,bt-24,'l1D',-1);rect(g,x,24+b,4,1,'l1B',-1);l1Boot(g,x-2,bt,false);});
  /* buste, col, ceinture */
  paint(g,8,17+b-up,back?L1_BODY_U:L1_BODY_D,L1L);
  /* tête et casque */
  paint(g,6,0+b-up,back?L1_HEAD_U:L1_HEAD_D,L1L);
  if(!back)l1Face(g,b-up,opt.face||'normal');
  /* bras : objet brandi = les deux bras levés */
  if(opt.armsUp){
    paint(g,1,4,['.B.B.B.','.B.B.B.','BBBBBB.','.BBBBb.','.BBBb..','.lLL...','.BBBb..','.BBBb..','.BBBb..','.BBBb..','..BBBV.','..BBBBb'],L1L);
    paint(g,24,1,['.dddd.','dhGGgd','DDDDDd','BVBBBb','lLLLLL','BVBBBb','BVBBBb','lLLLLL','BVBBBb','.BBBb.','.BBBb.','.BBBb.','vBBBBb','VBBBBb'],L1L);
    return g;
  }
  const hy=17+b+Math.max(0,sw)-up,cy=17+b+Math.max(0,-sw)-up;
  if(!back){
    paint(g,1,hy,L1_HAND,L1L);
    if(opt.shoot){paint(g,23,16+b,L1_CANNON_AIM,L1L);for(const [x,y] of [[22,18],[31,18],[22,22],[31,22],[26,14],[27,14],[26,26],[27,26]])g.set(x,y,'l1G',3);}
    else paint(g,24,cy-1,L1_CANNON,L1L);
  }else{
    paint(g,24,hy,L1_HAND,L1L,true);
    if(opt.shoot){paint(g,2,4+b,L1_CANNON_UP,L1L);for(const [x,y] of [[3,2],[6,2],[4,1],[5,1],[1,4],[8,4]])g.set(x,y,'l1G',3);}
    else paint(g,0,cy-1,L1_CANNON,L1L,true);
  }
  return g;
}
function l1Face(g,b,kind){
  const K=(x,y)=>g.set(x,y+b,'ink',0),F=(x,y)=>g.set(x,y+b,'l1F',3);
  if(kind==='normal')return;
  for(let y=9;y<15;y++)for(let x=9;x<23;x++)F(x,y);
  if(kind==='hurt'){          /* yeux > <, bouche ouverte */
    K(10,9);K(11,10);K(12,10);K(10,11);K(21,9);K(20,10);K(19,10);K(21,11);rect(g,14,12+b,4,3,'ink',0);g.set(15,13+b,'mouth',0);g.set(16,13+b,'mouth',0);return;}
  if(kind==='dead'){          /* yeux en croix */
    for(const ex of [10,19]){K(ex,9);K(ex+2,9);K(ex+1,10);K(ex,11);K(ex+2,11);}rect(g,14,13+b,4,1,'ink',0);return;}
  if(kind==='happy'){         /* yeux en arc, grand sourire */
    for(const ex of [10,19]){K(ex,10);K(ex+1,9);K(ex+2,10);}K(13,12);K(18,12);rect(g,14,13+b,4,1,'ink',0);}
}
/* profil (r ; l = miroir) : pose 0..3 comme sideLegs, -1 = immobile (jambes écartées comme sur le dessin) */
function l1SideGrid(dir,frame,opt){
  opt=opt||{};
  if(dir==='l')return mirror(l1SideGrid('r',frame,opt));
  const g=new Grid(32,32),st=frame<0,f=st?0:frame,b=st?0:WALK_BOB[f];
  const P=st?[17,9,0,0]:[[17,10,0,0],[14,12,1,0],[10,17,0,0],[14,12,0,1]][f];
  const leg=(x,l,far)=>{const bt=27-l;rect(g,x+1,24,4,bt-24,'l1D',far?1:-1);
    paint(g,x,bt,far?['.bbbb..','bbbbbb.','bbbbbbb','nnnnnnn']:['.VBBB..','VBBBBb.','BBBBBBb','nnnnnnn'],L1L);};
  leg(P[1],P[3],true);
  /* main ouverte derrière */
  paint(g,2,17+b+(st?0:(f===0?-1:f===2?1:0)),L1_HAND_R,L1L);
  leg(P[0],P[2],false);
  paint(g,10,17+b,L1_BODY_R,L1L);
  paint(g,6,0+b,L1_HEAD_R,L1L);
  /* bras-canon tendu vers l'avant ; au tir, la bouche s'illumine et crache une étincelle */
  paint(g,18,17+b,L1_CANNON_R,L1L);
  if(opt.shoot){g.set(30,19+b,'l1G',4);g.set(30,20+b,'l1G',4);g.set(31,19+b,'l1G',3);g.set(31,20+b,'l1G',3);g.set(31,18+b,'l1G',2);g.set(31,21+b,'l1G',2);g.set(30,18+b,'l1G',3);g.set(30,21+b,'l1G',3);}
  return g;
}
function l1Grid(dir,frame,opt){return dir==='l'||dir==='r'?l1SideGrid(dir,frame,opt):l1FrontGrid(dir,frame,opt);}
/* boules d'énergie (vertes comme sur le dessin) : petite 10 x 10, chargée 20 x 20 ; cœur blanc, anneau, éclats */
function l1BallGrid(big){
  const n=big?20:10,c=n/2,g=new Grid(n,n);
  if(big){
    for(const [dx,dy] of [[0,-9],[0,8],[-9,0],[8,0],[-6,-6],[5,5],[5,-6],[-6,5]])g.set(c+dx,c+dy,'l1G',dx&&dy?2:3);
    ell(g,c,c,7.4,7.4,'l1G',1);ell(g,c,c,6.2,6.2,'l1G',2);ell(g,c-.6,c-.6,4.6,4.6,'l1G',3);ell(g,c-1.2,c-1.2,2.6,2.6,'l1G',4);
  }else{
    ell(g,c,c,3.8,3.8,'l1G',2);ell(g,c-.5,c-.5,2.6,2.6,'l1G',3);ell(g,c-1,c-1,1.3,1.3,'l1G',4);
  }
  return g;
}
/* charge du canon (20 x 20, à centrer sur la bouche du canon) : grow[0..3] = étincelles qui se rassemblent,
   full[0..1] = anneau plein qui palpite. Le jeu teinte aussi le robot en vert (src/game.template.html). */
function l1ChargeGrid(full,f){
  const g=new Grid(20,20),c=10;
  if(full){
    const r=f?8:7;for(let a=0;a<16;a++){const t=a/16*6.283,x=c+Math.cos(t)*r,y=c+Math.sin(t)*r;g.set(x,y,'l1G',(a+f)%2?4:3);}
    for(let a=0;a<8;a++){const t=(a+.5+f*.5)/8*6.283;g.set(c+Math.cos(t)*(r-3),c+Math.sin(t)*(r-3),'l1G',4);}
    ell(g,c,c,2.2,2.2,'l1G',4);
  }else{
    const d=[9,7,5,3.5][f];
    for(let a=0;a<6;a++){const t=a/6*6.283+f*.35,x=c+Math.cos(t)*d,y=c+Math.sin(t)*d;g.set(x,y,'l1G',4);g.set(x+Math.cos(t),y+Math.sin(t),'l1G',2);}
    ell(g,c,c,.8+f*.4,.8+f*.4,'l1G',4);
  }
  return g;
}
/* capsule du Docteur L (objet 16 x 16) : coffret technologique blanc et bleu, gros « L » bleu, voyant vert */
function capsuleGrid(){
  const g=new Grid(16,16);
  paint(g,0,1,[
  '.....DddD.......',
  '....D....D......',
  '.VBBBBBBBBBBBBb.',
  'VBBBBBBBBBBBBBBb',
  'BBlllllllllllBBb',
  'BBlDDllllllGlBBb',
  'BBlDDlllllllLBBb',
  'BBlDDllllllllBBb',
  'BBlDDllllllllBBb',
  'BBlDDDDDDDlllBBb',
  'BBlDDDDDDDlllBBb',
  'BBLLLLLLLLLLLBBb',
  'bBBBBBBBBBBBBBbb',
  '.bbbbbbbbbbbbbb.'],L1L);
  return g;
}
/* =====================================================================
   PALAIS 2, LE MONDE MÉCHANT (artiste, 20/12/2026) : d'après docs/palais-2/carte.jpg
   Un peu plus sombre et inquiétant que le palais 1, jamais effrayant (public : enfants) :
   bêtes rondes aux grands yeux, couleurs franches de la carte (vert clair, rose, noir, jaune, gris).
   ===================================================================== */
ramp('scV',  ['#123a0c','#2a6a1a','#4ea02e','#7cd04e','#b4f084','#e6ffd0'],{base:3});   /* petit scorpion vert clair */
ramp('scR',  ['#440c2c','#80245a','#c04888','#ee7ab4','#ffaed6','#ffe6f2'],{base:3});   /* petit scorpion rose */
ramp('scK',  ['#040408','#0a0a14','#141424','#1e1e34','#2c2c4c','#4e5080','#b4bcf4'],{base:2}); /* roi scorpion : noir à reflets bleutés */
ramp('poi',  ['#2a0a3a','#5a1a7a','#8e34b8','#c060e8','#e8a8ff'],{noOl:true});            /* poison violet */
ramp('poiG', ['#1a4a10','#3c8c20','#78d040','#b8f070','#eaffc0'],{noOl:true});             /* reflet vert du poison */
ramp('fw',   ['#56525e','#7e7a88','#a8a4b0','#c6c3ce','#dddbe4','#f4f3f8'],{base:3});      /* sol blanc (étage du haut) */
ramp('fm',   ['#24130a','#3e2210','#5a3418','#704220','#8a552a','#a86c38'],{base:3});      /* sol marron (terrier) */
ramp('wal2', ['#15161c','#24262e','#353842','#464a55','#5e636f','#7f8590','#a4aab4'],{base:4}); /* murs gris, plus froids */
ramp('yel',  ['#4a3404','#8a640a','#c89a12','#f2c82a','#ffe36a','#fff8c8'],{base:3});      /* porte jaune */
ramp('spk',  ['#3a3e48','#6a707c','#a4aab6','#d8dde6','#ffffff']);                          /* pics */

/* ---------- petits scorpions (32 x 32, vus de dessus, ombrés APRÈS rotation) ----------
   Dessinés tournés vers la droite puis placés dans la direction voulue. Queue en crochet sur le côté
   (silhouette lisible d'un coup d'œil), deux pinces, 8 pattes, deux grands yeux ronds.
   frame 0/1 = marche ; att = attaque (vert : pinces grandes ouvertes en avant ; rose : dard levé, crachat) */
function scorpionGrid(m,dir,frame,att,spit){
  const g=new Grid(32,32);
  const tf=(lx,ly)=>{lx-=1.5;const dx=lx-16,dy=ly-16;
    if(dir==='l')return[16-dx,16+dy];if(dir==='d')return[16-dy,16+dx];if(dir==='u')return[16+dy,16-dx];return[lx,ly];};
  const sw=dir==='u'||dir==='d';
  const E=(cx,cy,rx,ry,mm,mode)=>{const p=tf(cx,cy);ell(g,p[0],p[1],sw?ry:rx,sw?rx:ry,mm,mode);};
  const L=(pts,mm,s)=>{for(let i=0;i<pts.length-1;i++){const a=tf(pts[i][0],pts[i][1]),b=tf(pts[i+1][0],pts[i+1][1]);line(g,a[0],a[1],b[0],b[1],mm,s);}};
  const P=(lx,ly,mm,s)=>{const p=tf(lx+.5,ly+.5);g.set(p[0],p[1],mm,s);};
  /* pattes : 4 de chaque côté, en deux groupes qui alternent */
  [13,15.5,18,20.5].forEach((rx,i)=>[-1,1].forEach(side=>{
    const sh=((i+(side>0?1:0))%2?1:-1)*(frame?1.2:-1.2)*(att?0:1),Y=v=>16+v*side;
    L([[rx,Y(3)],[rx-1+sh*.4,Y(6.5)],[rx-2.5+sh,Y(9)]],m,1);}));
  /* queue en crochet (sur le côté), dard sombre */
  const T=spit?[[10,16,3.2],[7,14.5,2.9],[5.5,11,2.7],[7,7.5,2.5],[10.5,5.5,2.3],[14,5.5,2]]
              :[[10,16,3.2],[6.8,15,2.9],[4.8,12,2.7],[5,8.5,2.5],[7.5,6,2.3],[11,5.2,2]];
  const tip=T[T.length-1];
  L([[tip[0]+1,tip[1]],[tip[0]+3.5,tip[1]+1.2]],'ink',0);P(tip[0]+3.5,tip[1]+1.7,'ink',0);
  for(const [x,y,r] of T)E(x,y,r,r,m,'sph');
  /* ventre en anneaux, puis tête */
  E(13.5,16,4.4,5,m,'sph');E(17.5,16,4.6,5.4,m,'sph');
  for(const lx of [12,15])for(let ly=11;ly<22;ly++){const p=tf(lx+.5,ly+.5);if(g.mat(p[0],p[1])===m)g.tone(p[0],p[1],-1);}
  E(22,16,4.2,4.6,m,'sph');
  /* pinces : bras + pince à deux doigts (ouverte en attaque pour le vert) */
  const open=att&&!spit,reach=open?3:0;
  [-1,1].forEach(side=>{const Y=v=>16+v*side;
    L([[24,Y(3)],[25.5+reach*.5,Y(6)],[26+reach*.7,Y(7)]],m,2);
    E(26.5+reach*.7,Y(8),3.2,2.7,m,'sph');
    const o=open?2.2:frame?0.8:0;
    L([[28.5+reach*.7,Y(6.6-o)],[30.5+reach*.3,Y(6-o)]],m,2);
    L([[28.5+reach*.7,Y(9.2+o*.3)],[30.5+reach*.3,Y(9+o*.5)]],m,1);
  });
  /* yeux ronds (blanc, pupille noire vers l'avant) */
  for(const s of [-1,1]){const y=s<0?13:17;P(22,y,'white',0);P(23,y,'white',0);P(22,y+1,'white',0);P(23,y+1,'ink',0);P(24,y,'ink',0);P(24,y+1,'ink',0);}
  /* crachat du rose : gueule ouverte, goutte violette */
  if(spit){P(26,15,'poi',3);P(26,16,'poi',2);P(27,15,'poi',4);P(27,16,'poi',3);P(28,15,'poiG',3);}
  return g;
}
/* projectile de poison (12 x 12, 2 images) : goutte violette, bulle verte */
function poisonGrid(f){
  const g=new Grid(12,12);
  ell(g,6,6+(f?.3:0),4.4+(f?.3:0),4.4-(f?.3:0),'poi',1);ell(g,5.6,5.6,3.2,3.2,'poi',2);ell(g,5,5,1.8,1.8,'poi',3);
  g.set(4,4,'poi',4);g.set(f?7:8,f?7:6,'poiG',3);g.set(f?8:7,f?7:8,'poiG',2);g.set(f?2:3,f?8:9,'poiG',2);
  return g;
}

/* ---------- roi scorpion : boss 64 x 64 (2 x 2 cases), face au joueur, vu de trois quarts ----------
   D'après le grand scorpion noir de la carte : noir à reflets bleutés, couronne d'or, grosse queue à dard
   qui passe au-dessus de la tête, deux grosses pinces. Yeux dorés (méchant mais pas effrayant).
   pose : 'idle0','idle1' (respire), 'walk0','walk1', 'tail' (le dard frappe devant), 'pinch' (pinces qui claquent), 'dead' */
function roiScorpionGrid(pose){
  const g=new Grid(64,64),m='scK',dead=pose==='dead',br=pose==='idle1'?1:0;
  const wk=pose==='walk0'?1:pose==='walk1'?-1:0,pinch=pose==='pinch',tail=pose==='tail';
  /* 8 pattes articulées (4 de chaque côté), qui alternent à la marche */
  const LEGS=[[[24,30],[14,26],[9,31]],[[23,35],[12,34],[7,39]],[[23,40],[12,42],[8,47]],[[25,44],[16,48],[12,53]]];
  LEGS.forEach((l,i)=>[-1,1].forEach(s=>{
    const X=v=>32+(v-32)*s,sh=((i+(s>0?1:0))%2?1:-1)*wk*2,dy=dead?3:0;
    thick(g,[[X(l[0][0]),l[0][1]],[X(l[1][0]),l[1][1]-2+sh+dy]],m,2);line(g,X(l[1][0]),l[1][1]-2+sh+dy,X(l[2][0]),l[2][1]+sh+dy,m,1);
    g.set(X(l[1][0]),l[1][1]-2+sh+dy,m,5);
  }));
  /* ventre (derrière la tête, plus haut à l'écran), anneaux à reflets */
  ell(g,32,25-br*.5,12,8+br*.5,m,'sph');ell(g,32,19,10,6.5,m,'sph');
  for(const y of [19,24,28])for(let x=20;x<45;x++){if(g.mat(x,y)===m)g.tone(x,y,-1);if(g.mat(x,y-1)===m)g.tone(x,y-1,1);}
  /* queue : segments qui montent derrière et passent AU-DESSUS de la tête, dard pointé vers toi */
  const TQ=dead?[[40,22,5],[46,24,4.6],[51,27,4.2],[55,31,3.8],[57,36,3.4],[57,41,3]]
          :tail?[[33,15,5],[36,9,4.8],[42,7,4.6],[46,11,4.2],[46,17,3.8],[44,23,3.4]]
               :[[33,14,5],[34,8,4.8],[39,4.6,4.6],[45,4.6,4.2],[49,8,3.8],[50,13,3.4]];
  const t=TQ[TQ.length-1];
  /* dard : crochet sombre à pointe claire */
  const dx=tail?-2:dead?0:-1,dy=tail?6:dead?5:5;
  thick(g,[[t[0],t[1]+2],[t[0]+dx,t[1]+dy]],m,1);g.set(t[0]+dx,t[1]+dy+1,'scK',6);g.set(t[0]+dx+1,t[1]+dy,'scK',5);
  for(const [x,y,r] of TQ){ell(g,x,y,r,r*.92,m,'sph');}
  for(let k=1;k<TQ.length;k++){const [x,y]=TQ[k];g.set(Math.round(x-1),Math.round(y-1),m,6);}
  /* tête (céphalothorax) */
  ell(g,32,37,13,9,m,'sph');
  /* pinces en « C » comme sur la carte : bras, paume ronde, deux gros doigts courbes (ouverts au repos, fermés quand elle claque) */
  const pz=pinch?5:0,op=pinch?0:1;
  [-1,1].forEach(s=>{const X=v=>32+(v-32)*s;
    thick(g,[[X(23),42],[X(18),46+pz*.5],[X(15),49+pz]],m,2);
    ell(g,X(14),52+pz,5.4,4.2,m,'sph');
    /* doigt extérieur (gros, courbe) et doigt intérieur, pointes claires */
    thick(g,[[X(9.5),53+pz],[X(8.5-op),57+pz],[X(10-op),60.5+pz],[X(12.5-op*.5),62+pz]],m,2);
    thick(g,[[X(17.5),55+pz],[X(18+op*1.5),58.5+pz],[X(16.5+op*2),61+pz]],m,1);
    g.set(X(13-op*.5),62+pz,m,6);g.set(X(16.5+op*2),61.5+pz,m,6);
  });
  /* reflets brillants : la carapace est vernie */
  for(const [x,y] of [[25,32],[26,31],[27,31],[24,22],[25,21],[26,21],[11,50],[12,49],[51,50],[52,49]])if(g.mat(x,y)===m)g.set(x,y,m,6);
  /* yeux dorés à pupille noire, sourcils en V */
  if(dead){for(const ex of [25,36]){for(let k=0;k<3;k++){g.set(ex+k,36+k,'gold',3);g.set(ex+2-k,36+k,'gold',3);}}}
  else for(const ex of [25,36]){rect(g,ex,36,3,3,'gold',3);g.set(ex,36,'gold',4);g.set(ex+(ex<32?2:0),37,'ink',0);g.set(ex+(ex<32?2:0),38,'ink',0);
    g.set(ex+(ex<32?-1:3),34,'gold',2);g.set(ex+(ex<32?0:2),34,'gold',2);g.set(ex+(ex<32?1:1),35,'gold',2);g.set(ex+(ex<32?2:0),35,'gold',2);}
  /* bouche : petits crochets */
  if(!dead){g.set(30,42,'scK',5);g.set(33,42,'scK',5);g.set(31,43,'ink',0);g.set(32,43,'ink',0);}
  /* couronne d'or sur la tête (tombée de travers quand il est vaincu) */
  if(dead){const c=new Grid(64,64);crown(c,32,0,14,3);for(let y=0;y<9;y++)for(let x=20;x<45;x++){const i=y*64+x;if(c.m[i])g.set(x+(y>>1)+12,y+46,c.m[i],c.s[i]);}}
  else crown(g,32,23-br,14,3);
  return g;
}

/* ---------- piège à pics (32 x 32) : plaque noire (les carrés noirs de la carte), 0 rentré, 1 à moitié, 2 sorti ---------- */
function piegeGrid(st){
  const g=new Grid(32,32);
  rect(g,2,2,28,28,'plast',2);
  for(let x=2;x<30;x++){g.set(x,2,'plast',4);g.set(x,29,'plast',0);}for(let y=2;y<30;y++){g.set(2,y,'plast',3);g.set(29,y,'plast',1);}
  for(const [x,y] of [[4,4],[26,4],[4,26],[26,26]]){g.set(x,y,'iron',3);g.set(x+1,y+1,'iron',1);}
  for(const cx of [9,16,23])for(const cy of [9,16,23]){
    ell(g,cx,cy+1,2.6,2,'dark',0);
    if(st===0){g.set(cx-1,cy,'spk',2);g.set(cx,cy,'spk',3);continue;}
    const h=st===1?3:6;
    for(let k=0;k<h;k++){const w=Math.round(k*2/(h-1));for(let i=-w;i<=w;i++)g.set(cx+i,cy+1-h+k,'spk',i<0?3:i===0?(k<2?4:3):1);}
    g.set(cx,cy-h,'spk',4);
  }
  return g;
}
/* ---------- porte jaune : s'ouvre seule quand la salle est vidée (0 ouverte, 1 à moitié, 2 fermée) ---------- */
function porteJauneGrid(st){
  const g=new Grid(32,32);doorFrame(g);
  for(let x=5;x<27;x++){g.set(x,4,'yel',5);g.set(x,5,'yel',1);}
  if(st===0){for(let x=5;x<27;x++)g.set(x,6,'yel',0);return g;}
  const bot=st===1?17:31;
  for(let y=6;y<=bot;y++)for(let x=5;x<27;x++){
    let s=3;if(x===5)s=5;else if(x===26)s=1;else if((x-5)%4===0)s=1;else if((x-5)%4===1)s=4;
    if(y===bot)s=0;if(y===bot-1)s=1;
    g.set(x,y,'yel',s);
  }
  /* emblème : une pince de scorpion stylisée en creux (la porte du monde méchant) */
  const cy=st===1?11:18;
  for(const [x,y] of [[13,-3],[12,-2],[12,-1],[12,0],[13,1],[14,2],[15,2],[16,2],[17,2],[18,1],[19,0],[19,-1],[18,-2],[14,-3],[17,-3],[17,-2]])g.set(x,cy+y,'yel',1);
  for(const [x,y] of [[13,-2],[13,-1],[13,0],[14,1],[18,0],[18,-1]])g.set(x,cy+y,'yel',5);
  return g;
}
/* ---------- trou 2 x 2 (64 x 64) qui descend au sous-sol : rebord de pierre, marches qui s'enfoncent dans le noir ---------- */
function trouGrid(){
  const g=new Grid(64,64);
  rect(g,2,2,60,60,'wal2',-1);
  for(let x=2;x<62;x++){g.set(x,2,'wal2',6);g.set(x,3,'wal2',5);g.set(x,61,'wal2',1);}for(let y=2;y<62;y++){g.set(2,y,'wal2',5);g.set(61,y,'wal2',1);}
  for(let k=0;k<12;k++){const x=4+((k*13)%54),y=4+((k*29)%54);if(x>8&&x<56&&y>8&&y<56)continue;g.set(x,y,'wal2',2);g.set(x+1,y,'wal2',2);}
  /* fosse : le noir s'épaissit vers le bas */
  for(let y=8;y<57;y++)for(let x=8;x<57;x++){const d=(y-8)/48;g.set(x,y,'dark',d<.2?2:d<.45?1:0);}
  /* marches qui descendent (de plus en plus sombres, de plus en plus étroites) */
  for(let k=0;k<6;k++){const y=8+k*6,x0=14+k*2,x1=50-k*2,s=Math.max(0,5-k);
    for(let x=x0;x<x1;x++){g.set(x,y,'wal2',s);g.set(x,y+1,'wal2',Math.max(0,s-1));g.set(x,y+2,'wal2',Math.max(0,s-2));}}
  for(let x=8;x<57;x++){g.set(x,8,'wal2',0);}for(let y=8;y<57;y++){g.set(8,y,'wal2',0);g.set(56,y,'wal2',3);}
  return g;
}
/* ---------- sols et murs du palais 2 ---------- */
/* sol blanc (étage du haut) : grandes dalles pâles, joints froids, fines fêlures et griffures de scorpion */
function floorWGrid(v){
  const g=brickTile(61+v*7,'fw',[{h:16,off:v&1?8:0,w:[16,16]},{h:16,off:v&1?0:8,w:[16,16]}],{mortar:1,speck:.02});
  if(v===1){line(g,4,5,8,9,'fw',1);line(g,8,9,7,13,'fw',1);line(g,8,9,12,10,'fw',1);}
  if(v===2)for(const k of [0,2,4]){line(g,20+k,20,23+k,26,'fw',2);}
  if(v===3){ell(g,24,8,2.2,1.6,'fw',2);g.set(23,7,'fw',4);}
  return g;
}
/* sol marron (sous-sol, le terrier) : terre tassée, cailloux, petits trous de terrier, racines */
function floorMGrid(v){
  const g=new Grid(32,32),r=rng(171+v*19);
  for(let y=0;y<32;y++)for(let x=0;x<32;x++){const h=hash(x+v*41,y+v*23),n=hash((x>>2)+v*7,(y>>2)+v*3);
    let s=3;if(n<.3)s=2;else if(n>.8)s=4;if(h<.08)s--;else if(h>.95)s++;g.set(x,y,'fm',clamp(s,0,5));}
  for(let k=0;k<6;k++){const x=r()*30+1,y=r()*30+1,rr=.8+r()*1.2;ell(g,x,y,rr*1.3,rr,'fm','sph');}
  if(v===1){ell(g,20,20,3,2.2,'fm',0);for(let x=17;x<24;x++)g.set(x,18,'fm',5);ell(g,20,20.6,2,1.4,'dark',0);}
  if(v===2){let x=2,y=24;for(let k=0;k<14;k++){g.set(x,y,'fm',1);x+=1;y+=(k%3===0)?-1:0;}}
  if(v===3){ell(g,8,9,2.4,1.8,'fm',1);ell(g,8,9.4,1.4,1,'dark',0);}
  return g;
}
/* murs gris du palais 2 : pierre plus froide et plus sombre, fissures */
function wall2FaceGrid(v){
  const g=brickTile(81+v*11,'wal2',[{h:8,off:0,w:[11,11,10]},{h:8,off:5,w:[10,11,11]},{h:8,off:v*4,w:[12,10,10]},{h:8,off:3,w:[10,12,10]}],{mortar:1,base:3,speck:.02});
  for(let x=0;x<32;x++){g.set(x,0,'wal2',6);g.set(x,1,'wal2',5);g.set(x,31,'wal2',0);}
  for(let y=26;y<31;y++)for(let x=0;x<32;x++)g.tone(x,y,y>=29?-2:-1);
  if(v===1){let x=20,y=3;for(let k=0;k<12;k++){g.set(x,y,'wal2',0);g.set(x+1,y,'wal2',5);y++;x+=(k%3===1)?-1:(k%4===3?1:0);}}
  if(v===2){line(g,5,12,9,15,'wal2',0);line(g,9,15,8,20,'wal2',0);}
  return g;
}
function wall2TopGrid(v){return stoneTile(91+v*5,'wal2',5,{base:3,mortar:1});}
/* =====================================================================
   CONSTRUCTION : tout est rendu UNE fois dans des canvas hors écran
   ===================================================================== */
const DIRS=['d','u','l','r'];
function buildArt(){
  const A={},rd=(g,o)=>render(g,o),noOl={outline:false};
  const per=(fn)=>{const o={};for(const d of DIRS)o[d]=fn(d);return o;};

  /* Bonnet-Vert */
  const H=A.hero={};
  H.stand=per(d=>rd(heroGrid(d,-1)));
  H.walk=per(d=>[0,1,2,3].map(f=>rd(heroGrid(d,f))));
  H.attack=per(d=>[0,1,2].map(f=>rd(heroAttackGrid(d,f))));
  H.slash=per(d=>[0,1,2].map(f=>slashCanvas(d,f)));
  H.shield=per(d=>rd(heroShieldGrid(d)));
  H.hold=rd(heroHoldGrid());
  H.hurt=rd(heroHurtGrid());
  H.dead=rd(heroDeadGrid());

  /* L-1, robot du Docteur L : PROVISOIRE (l'artiste le reprendra) */
  const R=A.l1={};
  R.stand=per(d=>rd(l1Grid(d,-1)));
  R.walk=per(d=>[0,1,2,3].map(f=>rd(l1Grid(d,f))));
  R.shoot=per(d=>rd(l1Grid(d,-1,{shoot:true})));
  R.hold=rd(l1FrontGrid('d',-1,{armsUp:true,face:'happy'}));
  R.hurt=rd(l1FrontGrid('d',-1,{face:'hurt',lift:[1,1]}));
  R.dead=rd(rotCW(l1FrontGrid('d',-1,{face:'dead'})));
  A.l1Ball={small:rd(l1BallGrid(false),noOl),big:rd(l1BallGrid(true),noOl)};
  A.l1Charge={grow:[0,1,2,3].map(f=>rd(l1ChargeGrid(false,f),noOl)),full:[0,1].map(f=>rd(l1ChargeGrid(true,f),noOl))};

  /* fourmis */
  A.ant={};
  for(const k of 'gro'){
    const o=A.ant[k]={};for(const d of ['r','d','l','u'])o[d]=[0,1,2].map(f=>rd(antGrid(k,d,f)));
    o.hit=per(d=>flash(o[d][0]));
  }
  /* boss */
  A.queen=[0,1,2].map(f=>rd(bossGrid('q',f)));A.queenHit=flash(A.queen[0]);
  A.king=[0,1,2].map(f=>rd(bossGrid('k',f)));A.kingHit=flash(A.king[0]);
  A.egg=rd(eggGrid());
  A.fireball=[0,1,2,3].map(f=>rd(fireballGrid(f)));
  A.laser={h:[0,1].map(laserCanvas)};A.laser.v=A.laser.h.map(c=>rotCanvas(c,1));

  /* sols et murs */
  A.floor={};for(const k of 'doyl')A.floor[k]=[0,1,2,3].map(v=>rd(FLOORS[k](v),noOl));
  A.wall={face:[0,1,2].map(v=>rd(wallFaceGrid(v,false),noOl)),
          faceMoss:[0,1,2].map(v=>rd(wallFaceGrid(v,true),noOl)),
          top:[0,1,2].map(v=>rd(wallTopGrid(v),noOl))};
  A.secret=rd(secretWallGrid(),noOl);
  A.rubble=rd(rubbleGrid());

  /* décor */
  const hv=(g,o)=>({h:rd(g,o),v:rd(transpose(g),o)});
  A.door={red:hv(doorRedGrid(),noOl),big:hv(doorBigGrid(),noOl),violet:{h:[],v:[]}};
  for(const s of [0,1,2]){const g=doorVioletGrid(s);A.door.violet.h.push(rd(g,noOl));A.door.violet.v.push(rd(transpose(g),noOl));}
  A.ladder=rd(ladderGrid(),noOl);
  const cv0=carpetGrid(false),cv1=carpetGrid(true);
  A.carpet={v:rd(cv0,noOl),vEnd:rd(cv1,noOl),vStart:rd(mirrorV(cv1),noOl),
            h:rd(transpose(cv0),noOl),hEnd:rd(transpose(cv1),noOl),hStart:rd(mirror(transpose(cv1)),noOl)};
  A.entrance=rd(entranceGrid(),noOl);
  A.block=rd(pushBlockGrid());
  A.blue={up:rd(blueBlockGrid(true)),down:rd(blueBlockGrid(false),noOl)};
  A.orb=[0,1].map(s=>rd(orbGrid(s)));
  A.save={on:rd(saveGrid(true)),off:rd(saveGrid(false))};
  A.stairs=rd(stairsGrid(),noOl);
  A.chest={closed:rd(chestGrid(false)),open:rd(chestGrid(true))};
  A.pot=rd(potGrid());
  A.turret=rd(turretGrid());
  A.iris={idle:irisCanvas(false),charge:irisCanvas(true)};
  A.torch=[0,1,2,3].map(torchCanvas);

  /* objets */
  const I=A.item={};
  I.key=rd(keyGrid());I.bigKey=rd(bigKeyGrid());I.jewel=rd(jewelGrid());
  I.heart=rd(heartGrid('full'));I.heartContainer=rd(heartGrid('container'));I.heartPiece=rd(heartGrid('piece'));
  I.coin=[0,1,2,3].map(f=>rd(coinGrid(f)));
  I.bomb=[0,1].map(f=>rd(bombGrid(f)));
  const ar=arrowGrid();I.arrow={r:rd(ar),l:rd(mirror(ar)),d:rd(transpose(ar)),u:rd(mirrorV(transpose(ar)))};
  I.bow=rd(bowGrid());I.boots=rd(bootsGrid());I.potion=rd(potionGrid());
  I.capsule=rd(capsuleGrid());
  A.explosion=[0,1,2,3,4,5].map(f=>rd(explosionGrid(f)));

  /* palais 2, le monde méchant */
  const scorp=(m,spit)=>{const o={};for(const d of DIRS)o[d]=[0,1].map(f=>rd(scorpionGrid(m,d,f,false,false)));
    o.attack=per(d=>rd(scorpionGrid(m,d,0,true,spit)));o.hit=per(d=>flash(o[d][0]));return o;};
  A.scorpionVert=scorp('scV',false);A.scorpionRose=scorp('scR',true);
  A.poison=[0,1].map(f=>rd(poisonGrid(f),noOl));
  const RS=A.roiScorpion={idle:[0,1].map(f=>rd(roiScorpionGrid('idle'+f))),walk:[0,1].map(f=>rd(roiScorpionGrid('walk'+f))),
    tail:rd(roiScorpionGrid('tail')),pinch:rd(roiScorpionGrid('pinch')),dead:rd(roiScorpionGrid('dead'))};
  RS.hit=flash(RS.idle[0]);
  A.piege={down:rd(piegeGrid(0)),half:rd(piegeGrid(1)),up:rd(piegeGrid(2))};
  A.porteJaune={h:[],v:[]};
  for(const s of [0,1,2]){const g=porteJauneGrid(s);A.porteJaune.h.push(rd(g,noOl));A.porteJaune.v.push(rd(transpose(g),noOl));}
  A.trou=rd(trouGrid(),noOl);
  A.floor.w=[0,1,2,3].map(v=>rd(floorWGrid(v),noOl));
  A.floor.m=[0,1,2,3].map(v=>rd(floorMGrid(v),noOl));
  A.wall2={face:[0,1,2].map(v=>rd(wall2FaceGrid(v),noOl)),top:[0,1,2].map(v=>rd(wall2TopGrid(v),noOl))};

  /* HUD : icônes 16 x 16 (à afficher × 2 ou × 3, image-rendering: pixelated) */
  A.hud={heartFull:I.heart,heartHalf:rd(heartGrid('half')),heartEmpty:rd(heartGrid('empty')),
         key:I.key,bigKey:I.bigKey,jewel:I.jewel,heartPiece:I.heartPiece,coin:I.coin[0],bomb:I.bomb[0],
         arrow:I.arrow.r,bow:I.bow,boots:I.boots,potion:I.potion};
  return A;
}

global.PalaisArt={buildArt,flash,rotCanvas,version:'2026-12-20',
  /* pour des sprites faits plus tard dans le jeu */
  engine:{RAMP,ramp,Grid,paint,rect,ell,line,render,mirror,mirrorV,transpose,rotCW}};
})(window);
