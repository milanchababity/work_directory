# importation data
from openalea.caribu.CaribuScene import CaribuScene
from openalea.caribu.visualisation import py_canview
from openalea.caribu.plantgl_adaptor import scene_to_cscene
from openalea.caribu.caributriangleset import CaribuTriangleSet
from openalea.plantgl.all import *
import openalea.plantgl.all as pgl
from pathlib import Path
from normal_panel import scene_modelling_normal
from MODULE_SOLAR_METEO.SOLAR_POS_METEO import coordinate_extraction
import pandas as pd 
import math
from time import time 
from pathlib import Path
from tqdm import tqdm
import datetime
from openalea.caribu.sky_tools import GenSky, GetLight, Gensun, GetLightsSun
from openalea.caribu.sky_tools import GetLight,GetLightsSun,Sun,Gensun
from SIGNAUX.MODULES.MODULE_SIGNAUX_PRINCIPAL import *
import json

def log(message):
    print('{0} {1}'.format(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), message), flush=True)
    
def fonction_separation_scene_rc_rs(scene):
    luz=[]
    fet=[]
    scene_final=Scene()
    id_luz=100000000
    id_fet=0
    for shp in scene:
        if shp.geometry.getName()=="100000000000":
            shape_luz=Shape(shp.geometry,id=id_luz)
            luz.append(shape_luz)
            id_luz+=1
        else:
            shape_fet=Shape(shp.geometry,id=id_fet)
            fet.append(shape_fet)
            id_fet+=1
    scene_luz=Scene(luz)
    scene_fet=Scene(fet)
    scene_final.add(scene_luz)
    scene_final.add(scene_fet)
    return scene_luz,scene_fet,scene_final


def scaled_fonction(scene,factor=0.1):
    scale_list=[]
    for obj in scene:
        scaled_final=Shape(pgl.Scaled((factor,factor,factor),obj.geometry),id=obj.id)
        scale_list.append(scaled_final)
    return scale_list

# use this fonction to fixe shape geometry downscaling
def color(scene, factor=0.1):
    scale_file = scaled_fonction(scene, factor)
    scale_f = []
    for obj in scale_file:
        new_shape = Shape(
            obj.geometry, 
            Material(Color3(34, 139, 34)), 
            id=obj.id
        )
        scale_f.append(new_shape) 
    return Scene(scale_f)


def rotation_scene(scene_init):
    x=[]
    for shape in scene_init:
        ob=AxisRotated(Vector3(0,0,1),math.pi/2,shape.geometry)
        obj_col=Shape(ob,Material(Color3(34, 139, 34)),id=shape.id)
        x.append(obj_col)
    return Scene(x)


## conbinaison des deux fonction
def semis_alfalfa_rc_rs(scene_init, nb_rangee, ecart_rangee, nb_plant, ecart_plant,orientation):
    alfalfa_sowing = []
    id_plant=0
    if orientation in ["sud","nord"]:
        start_x = -((nb_rangee - 1) * ecart_rangee) / 2
        start_y = -((nb_plant - 1) * ecart_plant) / 2
        for r in range(nb_rangee):
            for p in range(nb_plant):
                current_x = start_x + (r * ecart_rangee)
                current_y = start_y + (p * ecart_plant)
                for objet in scene_init:
                    data_scaled = Translated(Vector3(current_x, current_y, 0), objet.geometry)
                    data_final=Shape(data_scaled,id=id_plant)
                    alfalfa_sowing.append(data_final)
                    id_plant+=1
    else:
        scene_int=rotation_scene(scene_init)
        start_y = -((nb_rangee - 1) * ecart_rangee) / 2
        start_x = -((nb_plant - 1) * ecart_plant) / 2 
        for r in range(nb_rangee):
            for p in range(nb_plant):
                current_x = start_x + (p * ecart_plant)
                current_y = start_y + (r * ecart_rangee)
                for objet in scene_int:
                    data_scaled = Translated(Vector3(current_x, current_y, 0), objet.geometry)
                    data_final=Shape(data_scaled,id=id_plant)
                    alfalfa_sowing.append(data_final)
                    id_plant+=1
                    
    return Scene(alfalfa_sowing)




    

    
if __name__=="__main__":
    
    params_panel_couvert={
    "orientation":"sud",
    "type_panneau":"normal",
    "longueur_p":0.31, ### panel width
    "largeur_p":0.424,# panel length
    "resolution_p":0.4, # for the mesh when use mesh panel fonction
    "nb_panel":1, # the standard for simulation
    "nb_rangee":1, # the standard for simulation
    "ecart_panel":3.64,# about panel width to concatenate two panels
    "ecart_rangee":2.5, # dtistance between two divide(piqué)
    "hauteur_haut_p":4, # panel heigth max
    "hauteur_bas_p":4, # panel heigth min
    "panel_opacity":1, # beyon 1 for panel semitransparent
    "angle_p":0} # angle beta_p (tilt)
    
    
    bgeom_mixte_LD2=Scene(r'C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\Scene\LD2-asso-luz.bgeom')
    _,_,scene_mixteLD2=fonction_separation_scene_rc_rs(bgeom_mixte_LD2)

    scene_2=color(scene_mixteLD2,factor=0.01)
    log("rotate scene")
    
    log("scene panel")
    panel,poteau=scene_modelling_normal.type_panneau_orient_univ(params_panel_couvert)
    scene_panel=Scene(panel)
    
    log("merge scene panel an plant")
    scene_final=Scene()
    scene_final.add(scene_panel)
    scene_final.add(scene_2)
    
    log("caribu simulation without panel")
    latitude= 46.43
    DOY=172
    heure=12
    s=Sun.Sun()
    s._set_pos_astro(DOY,heure,3.14/180*latitude)
    sun =  Gensun.Gensun()(1, DOY, heure, latitude)
    sun = GetLightsSun.GetLightsSun(sun)
    sun_str_split = sun.split(' ')
    x=round(float(sun_str_split[1]),2)
    y=round(float(sun_str_split[2]),2)
    z=round(float(sun_str_split[3]),2)
    light = [tuple((float(sun_str_split[0]),tuple((float(sun_str_split[1]), float(sun_str_split[2]), float(sun_str_split[3])))))]
    
    log("caribu simulation without panel")
    infinite=(-0.53,-0.155,0.53,0.155)
    
    optique=get_optical_proprieties(scene_2,0.1,0.07,"RC",0.41,0.43,"RS",scene_panel)
    caribu_radiosity_LD2=CaribuScene(scene_final,opt=optique,pattern=infinite)
    
    log("hd1 simulation with panel ")
    _,aggLD22=caribu_radiosity_LD2.run(direct=False,simplify=True,infinite=True)
    
    log("fichier json")
    simulation_Rc_Rs="simulation_Rc_Rs_panel_1.json"
    with open (simulation_Rc_Rs,"w",encoding="utf-8") as f:
        json.dump(aggLD22,f,indent=4,ensure_ascii=False)
        
    
    log("compilation dataframe")
    data_rc_rs =pd.DataFrame({"Triangles":aggLD22["RC"]["Eabs"].keys(),
                              "Valeur_abs_RC":aggLD22["RC"]["Eabs"].values(),
                              "Valeur_Ei_RC":aggLD22["RC"]["Ei"].values(),
                              "Valeur_eabs_RS":aggLD22["RS"]["Eabs"].values(),
                              "Valeur_Ei_RS":aggLD22["RS"]["Ei"].values()}).set_index("Triangles")
    
    data_rc_rs.to_csv("DATA_RC_RS.csv")
    data_rc_rs["rapport_rc/rs_eabs"]=data_rc_rs["Valeur_abs_RC"]/data_rc_rs["Valeur_eabs_RS"]
    data_rc_rs["rapport_Ei"]=data_rc_rs["Valeur_Ei_RC"]/data_rc_rs["Valeur_Ei_RS"]
    data_rc_rs["rapport_RS/RC_abs"]=data_rc_rs["Valeur_eabs_RS"]/data_rc_rs["Valeur_abs_RC"]
    data_rc_rs["rapport_RS/RC_Ei"]=data_rc_rs["Valeur_Ei_RS"]/data_rc_rs["Valeur_Ei_RC"]
    
    data_rc_rs.to_csv("DATA_RC_RS_complet_panel.csv")
    
    log("dicctionnary")
    id=list(aggLD22["RC"]["Eabs"].keys())
    Rc_Eabs=list(aggLD22["RC"]["Eabs"].values())
    Rs_Eabs=list(aggLD22["RS"]["Eabs"].values())
    ratio_Eabs_Rc_Rs = [Rc / Rs if Rs != 0 else 0 for Rc, Rs in zip(Rc_Eabs, Rs_Eabs)]
    aggLD22["Ratio_Rc_Rs"] = dict(zip(id, ratio_Eabs_Rc_Rs))
    
    log("fichier json")
    simulation_Rc_Rs="simulation_Rc_Rs_panel_2.json"
    with open (simulation_Rc_Rs,"w",encoding="utf-8") as f:
        json.dump(aggLD22,f,indent=4,ensure_ascii=False)
    
    log("scene creation")
    
    scene_rc,_=caribu_radiosity_LD2.plot(aggLD22["RC"]["Eabs"],None,None,None,False)   
    scene_rs,_=caribu_radiosity_LD2.plot(aggLD22["RS"]["Eabs"],None,None,None,False)
    
    if scene_rc is not None:
        log("Sauvegarde de la scène...")
        scene_rc.save("RC_RS_panel_rc.bgeom")
    if scene_rs is not None:
        log("Sauvegarde de la scène...")
        scene_rs.save("RC_RS_panel_rs.bgeom")  
    else:
        log("ERREUR : La scène retournée par plot() est vide !")
    log("fichier json bien creer simulation terminated")
        
    
    
    
    