from openalea.caribu.CaribuScene import CaribuScene
from openalea.caribu.visualisation import py_canview
from openalea.caribu.plantgl_adaptor import scene_to_cscene
from openalea.caribu.caributriangleset import CaribuTriangleSet
import openalea.plantgl.all as pgl
from pathlib import Path
from normal_panel import scene_modelling_normal
from MODULE_SOLAR_METEO.SOLAR_POS_METEO import coordinate_extraction
import pandas as pd
import time
import datetime
from tqdm import tqdm
import matplotlib.pyplot as plt
import math

folder = Path("PAR_FSPM/Fescue-Alfalfa/Scene")
target_files = {"LD1-asso-luz.bgeom"}
from pathlib import Path

def fonction_triangle_mesh(x,y,ecart_rangee,orientation):
    points =[Vector3(-x/2,-y/2,0),Vector3(x/2,-y/2,0),Vector3(x/2,y/2,0),Vector3(-x/2,y/2,0)]
    sommet=[(0,1,2),(0,2,3)]
    mesh0=TriangleSet(points,sommet)
    rouge = Material(Color3(255,0, 0))
    if orientation in ["est","ouest"]:
        mesh1 = Translated(Vector3(0, -ecart_rangee/4, 0), mesh0)
        mesh2 = Translated(Vector3(0, -ecart_rangee/2, 0), mesh0)
        place_box0 = Shape(mesh0,rouge,id=0)
        place_box1 = Shape(mesh1,rouge,id=1)
        place_box2 = Shape(mesh2,rouge,id=2)
        
    else:
        mesh1 = Translated(Vector3(-ecart_rangee/4, 0, 0), mesh0)
        mesh2 = Translated(Vector3(-ecart_rangee/2,0 , 0), mesh0)
        place_box0 = Shape(mesh0,rouge,id=0)
        place_box1 = Shape(mesh1,rouge,id=1)
        place_box2 = Shape(mesh2,rouge,id=2)
    scene_final=Scene([place_box0,place_box1,place_box2])
    return scene_final


def survey_zone(ecart_rangee,orientation):
    zone_1 = Box(Vector3(0.1, 0.1, 0.001))
    rouge = Material(Color3(255,0, 0))
    geom0 = zone_1
    if orientation in ["est","ouest"]:  
        geom1 = Translated(Vector3(0, -ecart_rangee/4, 0), zone_1)
        geom2 = Translated(Vector3(0, -ecart_rangee/2, 0), zone_1)
        place_box0 = Shape(geom0,rouge,id=0)
        place_box1 = Shape(geom1,rouge,id=1)
        place_box2 = Shape(geom2,rouge,id=2)
    else :
        geom1 = Translated(Vector3(-ecart_rangee/4,0,0), zone_1)
        geom2 = Translated(Vector3(-ecart_rangee/2,0,0), zone_1)
        place_box0 = Shape(geom0,rouge,id=0)
        place_box1 = Shape(geom1,rouge,id=1)
        place_box2 = Shape(geom2,rouge,id=2)
    scene_final=Scene([place_box0,place_box1,place_box2])
    return scene_final

zone=fonction_triangle_mesh(0.1,0.1,2.5,"sud")
zone_box=survey_zone(2.5,"sud")
scene_panel1.add(zone_box)
scene_box=scene_panel1

scene_triangle=scene_panel
Viewer.display(scene_panel1)
scene_s=Scene(maize_centre)
scene_s.add(scene_panel)
Viewer.display(scene_s)

folder = Path("PAR_FSPM/Fescue-Alfalfa/Scene")

target_files = {"LD1-asso-luz.bgeom", "LD2-asso-luz.bgeom"}

scene = Scene()
used = set()

for file in folder.rglob("*.bgeom"):
    if file.name in target_files and file.name not in used:
        scene.add(Scene(str(file)))
        used.add(file.name)
        print("ajouté", file.name)

Viewer.display(scene)



scene_ld1=Scene(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\Scene\LD1-asso-luz.bgeom")
scene_ld2=Scene(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\Scene\LD2-asso-luz.bgeom")
scene_ass1=color(scene_ld1,factor=0.01)
s_soleil_ld=Scene(scene_ass1)

pan,poteau=scene_modelling_normal.type_panneau_orient_univ(params_panel_norm_sud)
scene_pan=Scene(pan)


s_soleil_ld.add(scene_pan)
Viewer.display(s_soleil_ld)

data_met={
    "start":"2025-09-03",
    "end":"2025-09-04",
    "tz":"Europe/Paris",
    "latitude":47.23,
    "longitude":3.30}
    # paramètres d'entrée du panneau

    
#### test
do=coordinate_extraction(data_met)
box=Box(Vector3(0.1,0.1,0.001))
triangle=scene_modelling_normal.fonction_triangle_mesh(0.1,0.1)

scene_box=scene_panel1
scene_triangle=scene_panel
doc_box=[]
doc_triangle=[]
for ind, row in enumerate(tqdm(do.itertuples(), total=len(do))):
        light = [(1,(row.x,row.y,row.z))]
        cs_box = CaribuScene(scene_box,light=light)
        raw_box,aggregate_box=cs_box.run(simplify=True, infinite=False) 
        dict_values_box=pd.DataFrame({"Triangles":list(aggregate_box["Ei"].keys()),"hours":[row.hour] * len(aggregate_box["Ei"]),"Ei":list(aggregate_box["Ei"].values())}).set_index("Triangles")
        doc_box.append(dict_values_box)
        cs_triangle = CaribuScene(scene_triangle,light=light)
        raw_tr,aggregate_tr=cs_triangle.run(simplify=True, infinite=False) 
        dict_values_tri=pd.DataFrame({"Triangles":list(aggregate_tr["Ei"].keys()),"hours":[row.hour] * len(aggregate_tr["Ei"]),"Ei":list(aggregate_tr["Ei"].values())}).set_index("Triangles")
        doc_triangle.append(dict_values_tri)
data_extract_box=pd.concat(doc_box,axis=0,join="outer",ignore_index=False)
data_extract_tri=pd.concat(doc_triangle,axis=0,join="outer",ignore_index=False)

data_extract_box_0=data_extract_box.groupby("Triangles").get_group(0)
data_extract_box_1=data_extract_box.groupby("Triangles").get_group(1)
data_extract_box_2=data_extract_box.groupby("Triangles").get_group(2)

data_extract_tri_0=data_extract_tri.groupby("Triangles").get_group(0)
data_extract_tri_1=data_extract_tri.groupby("Triangles").get_group(1)
data_extract_tri_2=data_extract_tri.groupby("Triangles").get_group(2)

# traitement de données
data_extract_box["heures_dt"]=pd.to_datetime(data_extract_box["hours"],format="%H:%M:%S")
data_extract_tri["heures_dt"]=pd.to_datetime(data_extract_tri["hours"],format="%H:%M:%S")
print(data_extract_box_1)
print(data_extract_tri_1)

fig,axes=plt.subplots(nrows=3,ncols=1)
axes[0].plot(data_extract_box_0["hours"].astype(str),data_extract_box_0["Ei"],ls="--",color="blue",label='box_sp')
axes[0].plot(data_extract_tri_0["hours"].astype(str),data_extract_tri_0["Ei"],ls="--",color="violet",label='triangle_sp')
axes[1].plot(data_extract_box_1["hours"].astype(str),data_extract_box_1["Ei"],ls="--",color="orange",lable='box_int')
axes[1].plot(data_extract_tri_1["hours"].astype(str),data_extract_tri_1["Ei"],ls="--",color="red",label="triangle_int")
axes[2].plot(data_extract_box_2["hours"].astype(str),data_extract_box_2["Ei"],ls="--",color="brown",label="box_int_p")
axes[2].plot(data_extract_tri_2["hours"].astype(str),data_extract_tri_2["Ei"],ls="--",color="gray",label='triangle_int_p')
fig.legend()
plt.show()

print(data_extract_box.head)
data_met={
    "start":"2025-05-03",
    "end":"2025-05-04",
    "tz":"Europe/Paris",
    "latitude":47.23,
    "longitude":3.30}
    # paramètres d'entrée du panneau
    
params_panel_norm_sud={
    "orientation":"sud",
    "type_panneau":"normal",
    "longueur_p":1, ### panel width
    "largeur_p":1,# panel length
    "resolution_p":0.4, # for the mesh when use mesh panel fonction
    "nb_panel":1, # the standard for simulation
    "nb_rangee":1, # the standard for simulation
    "ecart_panel":1,# about panel width to concatenate two panels
    "ecart_rangee":2.5, # dtistance between two divide(piqué)
    "hauteur_haut_p":4, # panel heigth max
    "hauteur_bas_p":4, # panel heigth min
    "panel_opacity":1, # beyon 1 for panel semitransparent
    "angle_p":0} # angle beta_p (tilt)

##### importation file bgeom 
scene1=Scene(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\Scene\HD2-asso-luz.bgeom")
scene2=Scene(r"C:\Users\mbabity\Documents\PlantGL\scene_light_plantgl_49.bgeom")
scene3=Scene(r"C:\Users\mbabity\Documents\PlantGL\as3c3.bgeom")
scene4=Scene(r"C:\Users\mbabity\Documents\PlantGL\as05c1.bgeom")
scene_hd=Scene(r"C:\Users\mbabity\Documents\PlantGL\alfa_panel_sud_ld.bgeom")
scene_ble=Scene(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Wheat-Pea\Scene\T1-1-080310.bgeom")

scene_ld=Scene(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\Scene\Profils_Horizontaux\LD2-asso-luz_sol.bgeom")


# can importation (alfalfa high density and low density)
alfalfa_hd1=(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Alfalfa\HD1-asso-luz_L.can")
alfalfa_ld1=(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Alfalfa\LD1-asso-luz_L.can")

maize=(r"C:\Users\mbabity\Documents\PlantGL\adelwheat\maize.can")
#fonction creation scene from canestra file
def can_to_scene(str_file):
    run=CaribuScene(str_file)
    run_scene=run.scene
    scene_final=run_scene.generate_scene(None)
    return scene_final

def centre_scene(scene):
    scene_centr=[]
    for obj in scene:
        vec=Translated(Vector3(-1.5,-1.5,0),obj.geometry)
        scene_centr.append(vec)
    return scene_centr



maize_centre=centre_scene(scene_maize)

panel,poteau=scene_modelling_normal.type_panneau_orient_univ(params_panel_norm_sud)

print(dir(panel))

scene_panel,scene_poteau=Scene(panel),Scene(poteau)
zmax = pgl.BoundingBox(scene_panel).getZMax()




scene_alfa_hd1_preco=color(al_hd1_precoce,factor=0.01)
zmaz_alfa_hd1_prec= pgl.BoundingBox(scene_alfa_hd1_preco).getZMax()

scene_alfa_hd2_tardif=color(al_hd2_tardif,factor=0.01)
zmaz_alfa_hd2_tardif= pgl.BoundingBox(scene_alfa_hd2_tardif).getZMax()



box=Box(Vector3(0.5,0.75,0.001))
box1=Translated(Vector3(0,-1.25,0),box)

scene_hd1_preco=Scene()
scene_hd1_preco.add(scene_panel)
scene_hd1_preco.add(scene_alfa_hd1_preco)
scene_hd1_preco.add(box1)

print(dir(scene_hd1_preco))

boxa=Scene([box1])
boxa.add(scene_panel)
scene_hd1_tardif=Scene()

Viewer.display(scene_hd1_preco)


cs=CaribuScene(scene_s)
raw,af=cs.run(infinite=False,simplify=True)
sc,_=cs.plot(raw["Ei"],0,1,0.2,True)


def scaled_fonction(scene,factor=0.1):
    scale_list=[]
    for obj in scene:
        scaled_final=Scaled((factor,factor,factor),obj.geometry)
        scale_list.append(scaled_final)
    return scale_list

# use this fonction to fixe shape geometry downscaling
def color (scene,factor=0.1):
    scale_file=scaled_fonction(scene,factor)
    scale_f=[]
    for obj in scale_file:
        color=Shape(obj,Material(Color3(34, 139, 34)))
        scale_f.append(color)
    return Scene(scale_f)



## conbinaison des deux fonction
def semis_alfalfa(scene_init, nb_rangee, ecart_rangee, nb_plant, ecart_plant,orientation):
    alfalfa_sowing = []
    if orientation in ["nord","sud"]:
        start_x = -((nb_rangee - 1) * ecart_rangee) / 2
        start_y = -((nb_plant - 1) * ecart_plant) / 2
        for r in range(nb_rangee):
            for p in range(nb_plant):
                current_x = start_x + (r * ecart_rangee)
                current_y = start_y + (p * ecart_plant)
                for objet in scene_init:
                    data_scaled = Translated(Vector3(current_x, current_y, 0), objet.geometry)
                    alfalfa_sowing.append(data_scaled)
    else:
        start_y = -((nb_rangee - 1) * ecart_rangee) / 2
        start_x = -((nb_plant - 1) * ecart_plant) / 2 
        for r in range(nb_rangee):
            for p in range(nb_plant):
                current_x = start_x + (p * ecart_plant)
                current_y = start_y + (r * ecart_rangee)
                for objet in scene_init:
                    data_scaled = Translated(Vector3(current_x, current_y, 0), objet.geometry)
                    alfalfa_sowing.append(data_scaled)
    return alfalfa_sowing

def color_semis(scale_file):
    scale_f=[]
    idx=0
    for obj in scale_file:
        color=Shape(obj,Material(Color3(34, 139, 34)),id=idx)
        scale_f.append(color)
        idx +=1
    return scale_f


#### automatisation importation
def scene_creation(assolement,scene_imp,factor=0.01):
    # loading informations
    nb_rangee=assolement.get("nb_rangee")
    nb_plant=assolement.get("nb_plant")
    ecart_rangee=assolement.get("ecart_rangee")
    ecart_plant=assolement.get("ecart_plant")
    orientation=assolement.get("orientation_panel")
    
    # downscaling bgeom
    scene_scale=color(scene_imp,factor)
    
    # sowing alfalfa
    raw_alfalfa=semis_alfalfa(scene_init=scene_scale,nb_rangee=nb_rangee,nb_plant=nb_plant,ecart_rangee=ecart_rangee,ecart_plant=ecart_plant,orientation=orientation)
    #coloring alfalfa
    plot_alfalfa=color_semis(raw_alfalfa)
    
    return Scene(plot_alfalfa)

### importation document can 
# alfalfa high density 
alfalfa_hd1= (r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Alfalfa\HD1-asso-luz_L.can") 
alfalfa_hd2= (r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Alfalfa\HD2-asso-luz_L.can")
mixte_hd1=(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Bispecifique\HD1-asso-luz.can")
mixte_hd2=(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Bispecifique\HD2-asso-luz.can")

Fetuque_HD1=(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Fescue\HD1-asso-luz_F.can")
Fetuque_HD2=(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Fescue\HD2-asso-luz_F.can")
Fetuque_LD1=(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Fescue\LD1-asso-luz_F.can")
Fetuque_LD2=(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Fescue\LD2-asso-luz_F.can")
## fetuque 
fet_hd1_precoce=can_to_scene(Fetuque_HD1)
fet_hd2_tardif=can_to_scene(Fetuque_HD2)
fet_ld1_precoce=can_to_scene(Fetuque_LD1)
fet_ld2_tardif= can_to_scene(Fetuque_LD2)

Viewer.display(fet_ld2_tardif)
# scene creation alfalfa high density
al_hd1_precoce=can_to_scene(alfalfa_hd1)
scene_alfalfa_hd1_precoce =color(al_hd1_precoce,factor=0.01) # factor 0.01 = passé de centimètre en mètre
scene_alfalfa_hd1_precoce.save("scene_alfafa_HD1.bgeom")

mixte_alfa_hd1=can_to_scene(mixte_hd1)
mixte_alfa_hd2=can_to_scene(mixte_hd2)

# dimension de maquette
x_max_hd_precoce,x_min_hd_precoce= pgl.BoundingBox(scene_alfalfa_hd1_precoce).getXMax(),pgl.BoundingBox(scene_alfalfa_hd1_precoce).getXMin()
y_max_hd_precoce,y_min_hd_precoce=pgl.BoundingBox(scene_alfalfa_hd1_precoce).getYMax(),pgl.BoundingBox(scene_alfalfa_hd1_precoce).getYMin()
z_max_hd_precoce= pgl.BoundingBox(scene_alfalfa_hd1_precoce).getZMax()
delat_x_hd_precoce,delat_y_hd_precoce =(x_max_hd_precoce-x_min_hd_precoce),(y_max_hd_precoce-y_min_hd_precoce)
delat_x_hd_precoce
delat_y_hd_precoce
z_max_hd_precoce

#high density tardif
al_hd2_tardif=can_to_scene(alfalfa_hd2)
al_hd2_tardif.save("test1.bgeom")
scene_alfalfa_hd2_tardif =color(al_hd2_tardif,factor=0.01)
Viewer.display(scene_paneau)
panel,poteau=scene_modelling_normal.type_panneau_orient_univ(params_panel_norm_sud)
scene_paneau=Scene(panel)
scene_paneau.add(scene_alfalfa_hd2_tardif)
scene_alfalfa_hd2_tardif.save("scene_alfafa_HD2.bgeom")

Viewer.display(scene_alfa_hd2_tardif)
# scene creation high density 

x_max_hd2_tardif,x_min_hd2_tardif= pgl.BoundingBox(scene_alfalfa_hd2_tardif).getXMax(),pgl.BoundingBox(scene_alfalfa_hd2_tardif).getXMin()
y_max_hd2_tardif,y_min_hd2_tardif=pgl.BoundingBox(scene_alfalfa_hd2_tardif).getYMax(),pgl.BoundingBox(scene_alfalfa_hd2_tardif).getYMin()
z_max_hd2_tardif= pgl.BoundingBox(scene_alfalfa_hd2_tardif).getZMax()

delat_x_hd2_tardif,delat_y_hd2_tardif =(x_max_hd2_tardif-x_min_hd2_tardif),(y_max_hd2_tardif-y_min_hd2_tardif)
delat_x_hd2_tardif
delat_y_hd2_tardif
z_max_hd2_tardif

# scene creation low density 

# alfalfa low density
alfalfa_ld1=(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Alfalfa\LD1-asso-luz_L.can")
alfalfa_ld2=(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Alfalfa\LD2-asso-luz_L.can")

# scene creation alfalfa low density
al_ld1_precoce=can_to_scene(alfalfa_ld1)
scene_alfalfa_ld1_precoce =color(al_ld1_precoce,factor=0.01)
scene_alfalfa_ld1_precoce.save("scene_alfafa_LD1.bgeom")


##calcul low density precoce
x_max_ld1_precoce,x_min_ld1_precoce= pgl.BoundingBox(scene_alfalfa_ld1_precoce).getXMax(),pgl.BoundingBox(scene_alfalfa_ld1_precoce).getXMin()
y_max_ld1_precoce,y_min_ld1_precoce=pgl.BoundingBox(scene_alfalfa_ld1_precoce).getYMax(),pgl.BoundingBox(scene_alfalfa_ld1_precoce).getYMin()
z_max_ld1_precoce= pgl.BoundingBox(scene_alfalfa_ld1_precoce).getZMax()
z_max_ld1_precoce

delat_x_ld1_precoce,delat_y_ld1_precoce =(x_max_ld1_precoce-x_min_ld1_precoce),(y_max_ld1_precoce-y_min_ld1_precoce)
delat_x_ld1_precoce
delat_y_ld1_precoce

# alfalfa low density tardif 
al_ld2_precoce=can_to_scene(alfalfa_ld2)
scene_alfalfa_ld2_tardif =color(al_ld2_precoce,factor=0.01)
scene_alfalfa_ld2_tardif.save("scene_alfafa_LD2.bgeom")
Viewer.display(scene_alfalfa_ld1_precoce)

# calcul low density tardif 
x_max_ld2_tardif,x_min_ld2_tardif= pgl.BoundingBox(scene_alfalfa_ld2_tardif).getXMax(),pgl.BoundingBox(scene_alfalfa_ld2_tardif).getXMin()
y_max_ld2_tardif,y_min_ld2_tardif=pgl.BoundingBox(scene_alfalfa_ld2_tardif).getYMax(),pgl.BoundingBox(scene_alfalfa_ld2_tardif).getYMin()
z_max_ld2_tardif= pgl.BoundingBox(scene_alfalfa_ld2_tardif).getZMax()
delat_x_ld2_tardif,delat_y_ld2_tardif =(x_max_ld2_tardif-x_min_ld2_tardif),(y_max_ld2_tardif-y_min_ld2_tardif)


delat_x_ld2_tardif
delat_y_ld2_tardif

sol_HD1=(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Sol\HD1-asso-luz_sol.can")
sol_HD2=(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\CAN\Sol\HD2-asso-luz_sol.can")
sol_hd1_scene=can_to_scene(sol_HD1)
sol_hd2_scene=can_to_scene(sol_HD2)
Viewer.display(sol_hd1_scene)
zmax=pgl.BoundingBox(sol_hd1_scene).getZMax()
zmax
import FONCTION_ANNEXE.SPECIES_SEPARATED_MODULE as SPECIES_SEPARATED_MODULE 








if __name__=="__main__":

    assollement={
    "nb_rangee":4,
    "nb_plant":4,
    "ecart_rangee":1,
    "ecart_plant":0.5,
    "orientation_panel":"sud"}

    params_panel_couvert={
    "orientation":"sud",
    "type_panneau":"normal",
    "longueur_p":1, ### panel width
    "largeur_p":1,# panel length
    "resolution_p":0.4, # for the mesh when use mesh panel fonction
    "nb_panel":1, # the standard for simulation
    "nb_rangee":1, # the standard for simulation
    "ecart_panel":3.64,# about panel width to concatenate two panels
    "ecart_rangee":2.5, # dtistance between two divide(piqué)
    "hauteur_haut_p":4, # panel heigth max
    "hauteur_bas_p":4, # panel heigth min
    "panel_opacity":1, # beyon 1 for panel semitransparent
    "angle_p":30} # angle beta_p (tilt)

    print("panel creation ")
    panel,poteau =scene_modelling_normal.type_panneau_orient_univ(params_panel_norm_sud)
    scene_paneau=Scene(panel)
    tinit=time.time()
    
    print("sowing alfalfa")
    semis_hd=semis_alfalfa(scene_hd,3,0.5,3,0.25,"sud")
    color_se=color_semis(semis_hd)
    scene_alfa_hd=Scene(color_se)
    scene_alfa_hd.add(scene_paneau)

    print("run caribu alfafla hd")
    caribus_s=CaribuScene(scene_alfa_hd,scene_unit="m")
    raw_c,agg_c=caribus_s.run(simplify=True,infinite=False)
    print("scene generated alfalfa hd")
    scene_hd,_=caribus_s.plot(raw_c["Ei"],0,1,0.01,True)
    scene_hd.save("alfa_panel_sud_hd.bgeom")

    print("sowing alfafa low density")
    semis_ld=semis_alfalfa(scene_ld,3,0.5,3,0.25,"sud")
    color_ld=color_semis(semis_ld)
    scene_alfa_ld=Scene(color_ld)
    scene_alfa_ld.add(scene_paneau)
    
    print("run caribu low ensity")
    caribus_l=CaribuScene(scene_alfa_hd,scene_unit="m")
    raw_ld,agg_ld=caribus_l.run(simplify=True,infinite=False)

    print("scene generated on low density alfalfa")
    scene_ld,_=caribus_l.plot(raw_ld["Ei"],0,1,0.01,True)
    scene_ld.save("alfa_panel_sud_ld.bgeom")
    
    t_final=time.time()
    print(t_final)
    delta_s=tinit-t_final
    temps_ecoule=delta_s/60
    print("time simulation en minute :",{temps_ecoule})









    
    
    
    
    
      




    









