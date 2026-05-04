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

def log(message):
    print('{0} {1}'.format(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), message), flush=True)



###
## fonction 
    # mixte fescue_alfalfa
bgeom_mixte_HD1=Scene(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\Scene\HD1-asso-luz.bgeom")

#fonction separated scene 
def fonction_separation_scene(scene):
    luz=[]
    fet=[]
    scene_final=Scene()
    for shp in scene:
        if shp.geometry.getName()=="100000000000":
            shape_luz=Shape(shp.geometry,id=0)
            luz.append(shape_luz)
        else:
            shape_fet=Shape(shp.geometry,id=1000)
            fet.append(shape_fet)
    scene_luz=Scene(luz)
    scene_fet=Scene(fet)
    scene_final.add(scene_luz)
    scene_final.add(scene_fet)
    return scene_luz,scene_fet,scene_final


def can_to_scene(str_file):
    run=CaribuScene(str_file)
    run_scene=run.scene
    scene_final=run_scene.generate_scene(None)
    return scene_final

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


def get_optical_proprieties(scene, abs_1, trans_1, band_name_1, abs_2, trans_2, band_name_2, panel_scene):
    # Initialize one single dictionary to hold all bands
    opt_config = {}

    # Setup Band 1
    opt_config[band_name_1] = {}
    for mat in scene:
        opt_config[band_name_1][mat.id] = (abs_1, trans_1)
    if panel_scene==None:
        opt_config=opt_config
    else:
        for po in panel_scene:
            opt_config[band_name_1][po.id] = (0.06, 0)
    
    # Setup Band 2
    opt_config[band_name_2] = {}
    for mat in scene:
        opt_config[band_name_2][mat.id] = (abs_2, trans_2)
    if panel_scene==None:
        opt_config=opt_config
    for po in panel_scene:
        opt_config[band_name_2][po.id] = (0.06, 0)
        
    # Return the single dictionary, NOT a list
    return opt_config

def get_optical_proprieties_real(scene, abs_1, trans_1, band_name_1, abs_2, trans_2, band_name_2, panel_scene):
    opt_config = {}

    # Initialisation des 3 sections : Band 1, Band 2 et le Ratio
    opt_config[band_name_1] = {}
    opt_config[band_name_2] = {}

    # Remplissage pour la scène standard
    for mat in scene:
        opt_config[band_name_1][mat.id] = (abs_1, trans_1)
        opt_config[band_name_2][mat.id] = (abs_2, trans_2)

    # Remplissage pour les panneaux (panel_scene)
    if panel_scene is not None:
        for po in panel_scene:
            opt_config[band_name_1][po.id] = (0.06, 0)
            opt_config[band_name_2][po.id] = (0.06, 0)


    return opt_config


###
if __name__=="__main__":

    log("parameters loading")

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
    "angle_p":0} # angle beta_p (tilt)
    
    data_met={
    "start":"2025-05-21",
    "end":"2025-05-22",
    "tz":"Europe/Paris",
    "latitude":47.23,
    "longitude":3.30}
    # paramètres d'entrée du panneau
     
    log("scene importation")
    t1=time()
    log("get light")
    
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
    

    
    log("scene uploading bgeom file")
    bgeom_mixte_HD1=Scene(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\Scene\HD1-asso-luz.bgeom")
    bgeom_mixte_HD2=Scene(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\Scene\HD2-asso-luz.bgeom")
    bgeom_mixte_LD1=Scene(r"C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\Scene\LD1-asso-luz.bgeom")
    bgeom_mixte_LD2=Scene(r'C:\Users\mbabity\Documents\PlantGL\PAR_FSPM\Fescue-Alfalfa\Scene\LD2-asso-luz.bgeom')
    
    log("scene_id creation")
    _,_,scene_mixteHD1=fonction_separation_scene(bgeom_mixte_HD1)
    _,_,scene_mixteHD2=fonction_separation_scene(bgeom_mixte_HD2)
    _,_,scene_mixteLD1=fonction_separation_scene(bgeom_mixte_LD1)
    _,_,scene_mixteLD2=fonction_separation_scene(bgeom_mixte_LD2)
    
    log("Scaling scene ")
    scene_HD1_scaled=color (scene_mixteHD1,factor=0.01)
    scene_HD2_scaled=color (scene_mixteHD2,factor=0.01)
    scene_LD1_scaled=color (scene_mixteLD1,factor=0.01)
    scene_LD2_scaled=color (scene_mixteLD2,factor=0.01)
    
    log("scene panel_modelling")
    panel,poteau=scene_modelling_normal.type_panneau_orient_univ(params_panel_couvert)
    scene_panel=Scene(panel)
    
    scene_HD1=Scene()
    scene_HD2=Scene()
    scene_LD1=Scene()
    scene_LD2=Scene()
    
    log("chargement panel scene")
    scene_HD1.add(scene_panel)
    scene_HD2.add(scene_panel)
    scene_LD1.add(scene_panel)
    scene_LD2.add(scene_panel)
    
    log("scene alfalfa duplication")
    
    hd1=semis_alfalfa_rc_rs(scene_HD1_scaled,3,0.31,8,0.30,"sud")
    hd2=semis_alfalfa_rc_rs(scene_HD2_scaled,3,0.31,8,0.30,"sud")
    ld1=semis_alfalfa_rc_rs(scene_LD1_scaled,1,1.06,8,0.30,"sud")
    ld2=semis_alfalfa_rc_rs(scene_LD2_scaled,1,1.06,8,0.30,"sud")
    
    log("band name loading")
    optical= get_optical_proprieties(hd1,0.1,0.7,"RC",0.41,0.43,"RS",scene_panel)
    
    log("final scene wwith panel")
    scene_HD1.add(hd1)
    scene_HD2.add(hd2)
    scene_LD1.add(ld1)
    scene_LD2.add(ld2)
    
    log("caribu simulation with panel")
    caribu_radiosity_HD1=CaribuScene(scene_HD1,light=light,opt=optical)
    #caribu_radiosity_HD2=CaribuScene(scene_HD2,light=light,opt=optical)
    #caribu_radiosity_LD1=CaribuScene(scene_LD1,light=light,opt=optical)
    #caribu_radiosity_LD2=CaribuScene(scene_LD2,light=light,opt=optical)
    
    
    log("caribu simulation without panel")
    #caribu_radiosity_HD11=CaribuScene(hd1,light=light)
    #caribu_radiosity_HD22=CaribuScene(hd2,light=light)
    #caribu_radiosity_LD11=CaribuScene(ld1,light=light)
    #caribu_radiosity_LD22=CaribuScene(ld2,light=light)
    
    path=str(Path.cwd())
    log("runing caribu with all scene vertical")
    log("hd1 simulation with panel ")
    
    _,aggHD1=caribu_radiosity_HD1.run(direct=False,simplify=True,infinite=False)
    data_rawHD1=pd.DataFrame({"points":list(aggHD1["Ei"].keys()),"valuers_Ei":list(aggHD1["Ei"].values())})
    data_rawHD1.to_csv(f"{path}\\OUTPUTS_ABSTRACT\\TURBID_MEDIUM_LIGHT\\data_rawHD1_panel_test.csv")
    log("hd2 simulation with panel")
    
    #_,aggHD2=caribu_radiosity_HD2.run(simplify=True,infinite=False)
    #data_rawHD2=pd.DataFrame({"points":list(aggHD2["Ei"].keys()),"valuers_Ei":list(aggHD2["Ei"].values())})
    #data_rawHD2.to_csv(f"{path}\\OUTPUTS_ABSTRACT\\TURBID_MEDIUM_LIGHT\\data_rawHD2_panel.csv")
    #log("ld1 simulation wit panel")
    #_,aggLD1=caribu_radiosity_LD1.run(simplify=True,infinite=False)
    #data_rawLD1=pd.DataFrame({"points":list(aggLD1["Ei"].keys()),"valuers_Ei":list(aggLD1["Ei"].values())})
    #data_rawLD1.to_csv(f"{path}\\OUTPUTS_ABSTRACT\\TURBID_MEDIUM_LIGHT\\data_rawLD1_panel.csv")
    #log("ld2 simulation with panel")
    #_,aggLD2=caribu_radiosity_LD2.run(simplify=True,infinite=False)
    #data_rawLD2=pd.DataFrame({"points":list(aggLD2["Ei"].keys()),"valuers_Ei":list(aggLD2["Ei"].values())})
    #data_rawLD2.to_csv(f"{path}\\OUTPUTS_ABSTRACT\\TURBID_MEDIUM_LIGHT\\data_rawLD2_panel.csv")
    
    #log("hd1 simulation without panel")
    
    #_,aggHD11=caribu_radiosity_HD11.run(simplify=True,infinite=False)
    #data_rawHD11=pd.DataFrame({"points":list(aggHD11["Ei"].keys()),"valuers_Ei":list(aggHD11["Ei"].values())})
    #data_rawHD11.to_csv(f"{path}\\OUTPUTS_ABSTRACT\\TURBID_MEDIUM_LIGHT\\data_rawHD11_plant.csv")
    #log("hd2 simulation without panel")
    
    #_,aggHD22=caribu_radiosity_HD22.run(simplify=True,infinite=False)
    #data_rawHD22=pd.DataFrame({"points":list(aggHD22["Ei"].keys()),"valuers_Ei":list(aggHD22["Ei"].values())})
    #data_rawHD22.to_csv(f"{path}\\OUTPUTS_ABSTRACT\\TURBID_MEDIUM_LIGHT\\data_rawHD22_plant.csv")
    #log("ld1 simulation without panel")
    
    #_,aggLD11=caribu_radiosity_LD11.run(simplify=True,infinite=False)
    #data_rawLD11=pd.DataFrame({"points":list(aggLD11["Ei"].keys()),"valuers_Ei":list(aggLD11["Ei"].values())})
    #data_rawLD11.to_csv(f"{path}\\OUTPUTS_ABSTRACT\\TURBID_MEDIUM_LIGHT\\data_rawLD11_plant.csv")
    #log("ld2 simulation without panel")
    
    #_,aggLD22=caribu_radiosity_LD22.run(simplify=True,infinite=False)
    #data_rawLD22=pd.DataFrame({"points":list(aggLD22["Ei"].keys()),"valuers_Ei":list(aggLD22["Ei"].values())})
    #data_rawLD22.to_csv(f"{path}\\OUTPUTS_ABSTRACT\\TURBID_MEDIUM_LIGHT\\data_rawLD22_plant.csv")
    
    t2=time()
    elapsed = (int((t2 - t1) * 10) / 10)/60
    log(f"time consuming for simulation, simulation successfully {elapsed}")
    

