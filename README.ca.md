[English](README.md) · **Català**

[![Laboratori Constel·lació · Espronceda Institute of Art & Culture · Generalitat de Catalunya, Departament de Cultura](docs/media/institutions.png)](https://www.espronceda.net/ca/constellation-lab/)

<div align="center">

![Krispy Kleen Motion Studio — Laboratori Constel·lació a Espronceda](docs/assets/studio-header.ca.svg)

**Converteix una actuació enregistrada en una animació.**

Captura de moviment en local per a artistes, intèrprets i creadors de mons immersius.

![Python 3.11](https://img.shields.io/badge/Python-3.11-c8cba7?style=flat-square&labelColor=202620)
![Processament local](https://img.shields.io/badge/Processament-local-b3c197?style=flat-square&labelColor=202620)
![Integració amb Unity](https://img.shields.io/badge/Unity-Humanoid_%2B_blendshapes-dad1aa?style=flat-square&labelColor=202620)
![Llicència MIT de l’estudi](https://img.shields.io/badge/Llic%C3%A8ncia-MIT-c8cba7?style=flat-square&labelColor=202620)

[Comença a capturar](#primers-passos) · [Descobreix l’estudi](#eines-de-captura-i-edició) · [Porta-ho a Unity](#integració-amb-unity) · [Recerca i resultats](docs/RESEARCH_AND_DEVELOPMENT.md) · [Crèdits](#crèdits)

</div>

---

## Del moviment a un món

Un gest, un vers, un assaig, un personatge que pren vida. **Krispy Kleen Motion Studio** transforma les gravacions de la càmera web i els vídeos que hi pugis en animacions esquelètiques i pistes d’expressió facial editables. Des d’una interfície local al navegador, pots revisar i exportar cada presa.

Un projecte del **Laboratori Constel·lació a [Espronceda](https://www.espronceda.net/ca/)**, creat per **Kris Pilcher** per treballar amb les arts en viu, la realitat mixta i els mons interactius. **Jeru / Lord Lyrical** va ser el primer personatge a incorporar-hi el moviment capturat.

![La mateixa actuació de Jeru vista des de tres angles en un esquelet de 61 articulacions](docs/media/jeru-motion.gif)

**Jeru en moviment** · Quatre segons de la presa de cos sencer. Segueix els canells a la vista de perfil per veure fins on s’acosten les mans a l’espectador.

## R+D experimental al Laboratori Constel·lació

L’estudi va néixer d’una pregunta de recerca aplicada. **Com podem convertir una actuació enregistrada en material reutilitzable per als mons immersius que creen els artistes?** Vam integrar els models, processar el moviment al llarg del temps, dissenyar el flux de treball de l’operador i adaptar l’animació a altres personatges. Després vam posar a prova el procés amb errors reals d’enregistrament i una actuació creada a Unity.

El projecte aporta eines de creació reutilitzables i documenta els resultats tècnics. Utilitza models existents i no ofereix xifres de precisió validades amb proves de referència. L’[informe de recerca i desenvolupament](docs/RESEARCH_AND_DEVELOPMENT.md) recull el procés, els materials lliurats, les verificacions i les limitacions. També inclou un text que es pot adaptar per justificar subvencions.

**Resultats de la recerca** · Prototip de captura local, procés d’animació compatible amb diverses eines, integració amb Unity, millores de fiabilitat i proves, estudi de cas de Jeru, codi font i eines de configuració reutilitzables.

## Eines de captura i edició

| Captura | Edició | Exportació i reutilització |
| :--- | :--- | :--- |
| Puja un vídeo o grava una presa amb la càmera web | Retalla l’actuació i tria la freqüència de mostreig | Exporta en **BVH**, **glTF** o **Unity JSON** |
| Estima el moviment corporal amb **SAM 3D Body** i NVIDIA CUDA | Suavitza el moviment, inverteix la presa com en un mirall o enllaça el final amb l’inici per crear un bucle | Genera un clip **Humanoid `.anim`** a Unity |
| Fes servir **MediaPipe** per seguir el cos i les mans amb la CPU | Gira al voltant de l’esquelet i desplaça’t per la línia de temps | Assigna les pistes d’expressió a **blendshapes** compatibles |
| Captura les expressions facials per separat | Revisa les preses desades i comprova en quins fotogrames hi ha seguiment | Conserva en local el vídeo original, les estimacions sense processar i els registres |

**Un intèrpret. La teva estació de treball. Els teus enregistraments.** Els models s’executen en local. Quan graves amb la càmera web, l’aplicació només demana accés al vídeo i no demana accés al micròfon. El processament crea una còpia de treball normalitzada sense so i conserva el fitxer original.

> **Com interpretar la captura.** El sistema estima el moviment a partir d’una sola càmera. Els resultats no equivalen a mesures òptiques de referència. Cal veure els dits i la cara amb prou detall. Si la cara és petita o queda tapada, pot ser que no es generi cap pista facial, encara que la captura corporal funcioni bé.

## Primers passos

### Windows · Instal·lació des del codi font

Instal·la **Python 3.11** i executa aquestes ordres al PowerShell per clonar el repositori i posar en marxa l’estudi.

```powershell
git clone https://github.com/krispatl/krispy-kleen-motion-studio.git
cd krispy-kleen-motion-studio
./Setup-Windows.ps1
./Start-KrispyKleen.cmd
```

L’instal·lador prepara les dependències de la CPU i descarrega el model facial. L’estudi s’obre a **[127.0.0.1:8840](http://127.0.0.1:8840/)**. Si graves amb la càmera web, permet-hi l’accés.

### macOS i Linux · Instal·lació des del codi font

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/download_face.py
python launch.py
```

Fes servir el motor de CPU si el sistema no disposa d’un entorn NVIDIA CUDA compatible. La versió empaquetada per a Windows és la que s’ha provat més. A macOS i Linux es treballa des del codi font i encara no s’han verificat versions d’escriptori.

### Primera presa

1. **Incorpora una actuació.** Puja un vídeo o tria **Webcam → Enable camera → Record → Stop recording**.
2. **Tria què vols capturar.** Activa el cos, els dits o les expressions facials, en qualsevol combinació. Tria MediaPipe amb CPU o configura SAM amb CUDA.
3. **Delimita el fragment.** Ajusta l’inici, el final, la freqüència de mostreig i el suavitzat. Si el final és `0`, es processa tot el clip. Els valors predeterminats són 24 fotogrames per segon, 80 ms de suavitzat i moviment sense desplaçament global.
4. **Extreu el moviment i revisa’l.** Quan acabi l’extracció, reprodueix l’animació o recorre la línia de temps de l’esquelet. Comprova quan hi ha seguiment.
5. **Exporta la presa.** Descarrega l’animació en el format que prefereixis o baixa el paquet complet de la presa.

Per a un primer pla de la cara, desactiva **Capture body** i mantén activada l’opció **Capture facial expressions**. Il·lumina bé la cara i procura que ocupi bona part de l’enquadrament i que res no la tapi. L’extracció facial fa servir el model local i funciona sense SAM ni GPU.

<details>
<summary><strong>Com millorar l’enregistrament</strong></summary>

En les preses de cos sencer, mantén la càmera fixa, il·lumina bé l’intèrpret i enquadra tot el cos, inclosos els peus. Sempre que sigui possible, evita el desenfocament de moviment i que les extremitats es creuin. Un enquadrament més proper permet apreciar millor les mans i les expressions. Sovint convé gravar un primer pla de la cara per separat.

Augmentar la freqüència de mostreig de sortida no permet recuperar un moviment que no es va enregistrar. Abans d’utilitzar l’animació en una producció, revisa la posició estimada de les mans i el contacte dels peus amb el terra.

La càmera web grava primer el vídeo original. El sistema extreu el moviment **després de l’enregistrament**. SAM no processa la imatge en directe. La captura facial estima les expressions visibles sense generar sincronització labial per fonemes a partir de l’àudio. Ara per ara cal sincronitzar manualment les preses facials independents a Unity o en una eina de creació de contingut digital (DCC).

</details>

## Afegeix el motor SAM per a GPU

L’estudi integra [SAM 3D Body de Meta](https://github.com/facebookresearch/sam-3d-body) i delimita un sol intèrpret amb un rectangle a cada fotograma. **Els pesos del model no s’hi inclouen.**

1. Demana accés als [pesos de SAM 3D Body ViT-H](https://huggingface.co/facebook/sam-3d-body-vith) i accepta les condicions del proveïdor.
2. Executa l’script de configuració de la GPU i indica un directori adequat per a l’entorn d’execució.

```powershell
./Setup-GPU.ps1 -RuntimeDirectory 'D:/KrispyKleenRuntime/gpu'
```

3. Inicia sessió a Hugging Face quan se’t demani. No copiïs els tokens d’accés al codi ni al xat.
4. Obre **Engine setup** a l’estudi per revisar els camins i tria **SAM 3D Body · CUDA**.

El fitxer `model_config.yaml` ha de ser al mateix directori que `model.ckpt`. També cal el model MHR. La inferència amb GPU s’executa en un entorn Python independent per aïllar les dependències de CUDA de l’aplicació d’escriptori. Si falla, el motor ho indica explícitament i no substitueix els resultats pels de la CPU.

<details>
<summary><strong>Maquinari i entorn de treball</strong></summary>

Es va provar la inferència de SAM amb una **NVIDIA RTX 5060 amb 8 GB de VRAM** i l’entorn de desenvolupament de PyTorch amb CUDA que es descriu a [VALIDATION.md](VALIDATION.md). L’instal·lador per a equips nous especifica Python 3.11 i PyTorch 2.7.1 amb CUDA 12.8. Durant la validació original no es va verificar una instal·lació completa del motor de GPU en un equip nou.

La còpia del codi de SAM inclosa al repositori correspon al commit `b5c765a0d89d789985e186d396315e7590887b94`. SAM reconstrueix el cos a partir d’imatges. L’estudi hi afegeix el mostreig del vídeo, la depuració de les dades, la gestió de les preses i l’exportació d’animacions. No inclou segmentació addicional de persones, calibratge automàtic de la càmera ni seguiment de la identitat de diverses persones.

</details>

## Integració amb Unity

Copia la carpeta `integrations` al directori `Assets` del projecte de Unity. El reproductor en temps d’execució i l’eina de l’editor que genera els clips admeten **ossos Humanoid**, **dits** i **blendshapes facials** compatibles.

1. Descarrega el fitxer **Unity JSON** (`motion.json`) d’una presa ja processada i importa’l a Unity com a `TextAsset`.
2. Fes servir un personatge amb un **Humanoid Avatar** vàlid i situa’l inicialment en la postura neutra en T.
3. Tria **Krispy Kleen → Motion Studio → Bake Animation**.
4. Assigna l’Animator del personatge i el JSON de moviment i desa el clip `.anim`.
5. Fes servir el clip en un controlador Animator o a Timeline. També pots utilitzar `JeruMotionPlayer` per reproduir-lo en temps d’execució.

Cada canal facial s’assigna al *blendshape* que té el mateix nom. També s’admet el nom de la malla com a prefix seguit d’un punt. Pots personalitzar les correspondències i la intensitat. Les preses exclusivament facials deixen intactes els ossos del cos. Les corbes d’animació facial conserven la jerarquia de la malla de destinació. Les corbes musculars Humanoid es poden adaptar a altres avatars compatibles.

Quan avaluïs una captura, desactiva els altres sistemes que controlin l’animació o la cara del personatge de prova. En les integracions de Jeru, l’animació procedimental, SALSA o altres sistemes facials poden estar controlant les mateixes propietats.

> **Jeru a la producció de Unity.** La presa corporal recuperada es va integrar posteriorment en un projecte de producció independent a Unity. S’hi reprodueix el moviment de tot el cos fora de la seqüència de combat amb el drac. Els recursos del personatge, la coreografia de l’escena i els APK per al visor no formen part d’aquest repositori. En aquella gravació de cos sencer, feta des de lluny, el sistema de seguiment facial de l’estudi no va detectar cap cara. La recuperació de l’animació facial d’aquesta presa continua pendent.

### Tria el format d’exportació

| Format | Ús recomanat | Contingut |
| :--- | :--- | :--- |
| **Unity JSON** | Adaptar el moviment a un altre personatge, reproduir-lo en temps d’execució i generar clips | Cos, dits, valors d’expressió facial i indicadors de seguiment |
| **BVH** | Transferir moviment amb Blender o altres eines DCC | Animació esquelètica en metres |
| **glTF** | Examinar esquelets animats | Jerarquia d’articulacions i animació incorporada, sense la malla del personatge vinculada a l’esquelet |
| **Face JSON** | Treballar les expressions per separat | Valors d’expressió i disponibilitat del seguiment facial a cada fotograma |
| **Take bundle** | Arxivar el resultat d’una extracció | Animació exportada, estimacions sense processar i metadades de la presa |

L’estudi no disposa d’un exportador FBX natiu. Si necessites aquest format, importa l’animació esquelètica en una eina DCC, adapta-la al personatge i exporta-la des d’allà en FBX.

## Procés de captura i animació

```mermaid
flowchart LR
    A["Vídeo pujat o gravat amb la càmera web"] --> B["Normalització local del vídeo"]
    B --> C["SAM CUDA / MediaPipe CPU"]
    B --> D["Face Landmarker"]
    C --> E["Depuració i esquelet de proporcions fixes"]
    D --> F["Pistes d’expressió i disponibilitat"]
    E --> G["Revisió / BVH / glTF / Unity JSON"]
    F --> G
    G --> H["Adaptació al personatge i creació del clip a Unity"]
```

<details>
<summary><strong>Mapa del repositori</strong></summary>

```text
app/                 API local, motors de captura i procés d’animació
  static/            Interfície web i visor de l’esquelet
integrations/        Reproductor i eina de creació de clips a Unity
scripts/             Eines de descàrrega de models i distribució
tests/               Proves de moviment, exportació, API i regressió
vendor/sam-3d-body/  Codi d’inferència de SAM en una versió fixada
docs/assets/         Material gràfic del README
Setup-Windows.ps1    Configuració de l’entorn de CPU
Setup-GPU.ps1        Configuració de l’entorn independent de CUDA
launch.py            Punt d’entrada de l’estudi local
```

</details>

## Desenvolupament i empaquetatge

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
```

Les proves del codi font comproven la integritat de les exportacions, el processament de les pistes facials, l’ordre dels dits, la validació de l’accés local i el mostreig de vídeos amb pocs fotogrames per segon. També detecten regressions relacionades amb el bloqueig del fitxer de progrés a Windows. Les comprovacions anteriors dels models i de Unity es documenten a [VALIDATION.md](VALIDATION.md). La integració contínua no descarrega pesos d’accés restringit ni executa proves d’integració amb la GPU o Unity.

Per empaquetar l’aplicació de Windows des d’un entorn ja configurat, executa les ordres següents.

```powershell
python scripts/download_face.py
python -m pip install pyinstaller==6.13.0 backports.tarfile==1.2.0
python -m PyInstaller --distpath dist KrispyKleenMotionStudio.spec
python scripts/package.py
```

L’eina col·loca els fitxers de configuració, la còpia del codi font d’inferència i els scripts de Unity al costat de l’executable. També crea els ZIP de distribució a `dist`. Fes la compilació en un directori de sortida nou per protegir les preses que tinguis desades en una instal·lació existent.

## Límits pràctics

- **Un sol intèrpret.** La zona de retall és fixa i s’expressa en coordenades normalitzades. No es pot canviar d’intèrpret ni seguir diverses persones alhora.
- **61 articulacions.** L’esquelet té 21 articulacions del cos i 40 de les mans, inclosos els nodes dels extrems dels dits.
- **Fins a 52 valors d’expressió facial** amb indicadors de disponibilitat. Si es perd el seguiment facial durant un interval llarg, l’expressió torna a la posició neutra. El sistema indica quan no detecta la cara.
- **Estimació amb una sola càmera.** La torsió axial, la profunditat, el moviment de la càmera, les ocultacions i els contactes en limiten la precisió. No hi ha cap sistema que fixi els peus a terra ni resolgui el contacte amb el sòl.
- **Moviment sense desplaçament global per defecte.** Si deixes lliure el node arrel, el desplaçament estimat és aproximat. No es mesura la trajectòria real a l’espai.
- **Ús local.** El servidor només escolta a la interfície local i comprova l’origen i l’amfitrió de les peticions. No està preparat per oferir un servei allotjat per a diversos usuaris.
- **Límits de cada presa.** Es poden pujar fins a 2 GB i processar fins a 10 minuts i 18.000 mostres de sortida. Els formats de vídeo admesos són MP4, MOV, WebM, MKV, AVI i M4V.

Les preses i els diagnòstics es desen a `data/takes/`. Defineix `JERU_DATA` per triar un altre directori de dades. Git exclou els models descarregats, els entorns locals, les gravacions, els camins específics de cada equip i les credencials.

---

## Crèdits

**Un projecte del Laboratori Constel·lació a Espronceda**  
**Creat per Kris Pilcher**

El codi original de l’estudi es distribueix amb [llicència MIT](LICENSE). El codi i els pesos de SAM es regeixen per les [condicions pròpies de SAM](SAM-LICENSE.txt). Google MediaPipe i la resta de dependències conserven les seves llicències respectives. Consulta la procedència dels materials a [ATTRIBUTION.md](ATTRIBUTION.md).

<div align="center">

<sub>L’actuació com a material. L’animació com a possibilitat.</sub>

</div>
