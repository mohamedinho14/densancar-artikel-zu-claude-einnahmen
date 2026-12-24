"""Baut die Gasse in Unreal auf. Im Editor: Tools > Execute Python Script... > diese Datei.
Liest unreal/daten (von export.py erzeugt) und legt alles unter /Game/Alexandria ab."""
import json
import os
import shutil

import unreal

PROJEKT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
REPO = os.path.normpath(os.path.join(PROJEKT, '..', '..'))
DATEN = os.path.join(REPO, 'unreal', 'daten')
ZIEL = '/Game/Alexandria'
KARTE = ZIEL + '/Gasse'
# Teile ohne Zusammenstoss: Kabel, Kleinmuell, Schilder, Waesche
OHNE_KOLLISION = ('SM_kabel_wimpel', 'SM_kleinmuell', 'SM_pfuetzen', 'SM_umgebung', 'SM_NAME_', 'SM_WAND_', 'SM_SIGN_', 'SM_WAESCHE_', 'SM_DISH', 'SM_AWN_')
# Das eigene Tuktuk und Karim steuert der Spieler, sie werden nicht fest hingestellt
SPIELER = ('SM_TUKTUK_', 'SM_P_karim_fahrer')

EAL = unreal.EditorAssetLibrary
AKTEURE = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
NETZE = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
TEILE = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)


def meldung(text):
    unreal.log('[Alexandria] ' + text)


def daten_kopieren():
    ziel = os.path.join(PROJEKT, 'Content', 'Daten')
    os.makedirs(ziel, exist_ok=True)
    quellen = [os.path.join(REPO, 'story', n) for n in ('missions.json', 'texte_ar.json', 'texte_en.json', 'texte_de.json')]
    quellen += [os.path.join(REPO, 'corniche', 'fonts', 'Cairo.ttf'), os.path.join(DATEN, 'orte.json')]
    for q in quellen:
        shutil.copy(q, ziel)


def importieren(gruppe):
    ordner = f'{ZIEL}/Netze/{gruppe}'
    if EAL.does_directory_exist(ordner) and EAL.list_assets(ordner, recursive=True):
        meldung(f'{gruppe}: schon da')
        return
    leitung = unreal.InterchangeGenericAssetsPipeline()
    leitung.set_editor_property('reimport_strategy', unreal.ReimportStrategyFlags.APPLY_NO_PROPERTIES)
    netz = leitung.get_editor_property('mesh_pipeline')
    netz.set_editor_property('combine_static_meshes', False)
    netz.set_editor_property('build_nanite', False)
    netz.set_editor_property('import_skeletal_meshes', False)
    optionen = unreal.InterchangePipelineStackOverride()
    optionen.add_pipeline(leitung)
    auftrag = unreal.AssetImportTask()
    auftrag.set_editor_property('filename', os.path.join(DATEN, gruppe + '.glb'))
    auftrag.set_editor_property('destination_path', ordner)
    auftrag.set_editor_property('automated', True)
    auftrag.set_editor_property('replace_existing', True)
    auftrag.set_editor_property('save', True)
    auftrag.set_editor_property('options', optionen)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([auftrag])


def netze_finden(namen):
    """Name aus aufstellung.json -> StaticMesh"""
    gefunden = {}
    for pfad in EAL.list_assets(ZIEL + '/Netze', recursive=True):
        kurz = pfad.split('/')[-1].split('.')[0]
        if kurz in namen:
            a = EAL.load_asset(pfad)
            if isinstance(a, unreal.StaticMesh):
                gefunden[kurz] = a
    return gefunden


def achsen_pruefen(netze, masse):
    """Bricht ab, falls Unreal die Achsen anders dreht als erwartet. Sonst stuende die Gasse durcheinander."""
    schlecht = 0
    probe = [n for n in netze if n.startswith('SM_haus_')][:40]
    for n in probe:
        b = netze[n].get_bounding_box()
        x0, y0, z0, x1, y1, z1 = [v * 100 for v in masse[n]]
        ist = (b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z)
        soll = (x0, -y1, z0, x1, -y0, z1)
        if max(abs(i - s) for i, s in zip(ist, soll)) > 5:
            schlecht += 1
            if schlecht == 1:
                unreal.log_error(f'[Alexandria] Achsen oder Massstab falsch bei {n}: ist {ist}, soll {soll}')
    if schlecht:
        raise RuntimeError('Import passt nicht zur Aufstellung, siehe Meldung oben')


def netz_einstellen(name, netz, dreiecke):
    kollision = not name.startswith(OHNE_KOLLISION)
    koerper = netz.get_editor_property('body_setup')
    if koerper and kollision:
        koerper.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    # Nanite nur fuer feine Netze; der Boden bleibt normal, damit die Raeder genau aufliegen
    if dreiecke > 4000 and name != 'SM_gassenboden':
        nanite = NETZE.get_nanite_settings(netz)
        nanite.set_editor_property('enabled', True)
        NETZE.set_nanite_settings(netz, nanite, True)
    EAL.save_loaded_asset(netz, False)


def hinstellen(name, netz, orte):
    """Ein Akteur je Bauteil mit allen Kopien als Instanzen"""
    akteur = AKTEURE.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0))
    akteur.set_actor_label(name)
    akteur.set_folder_path('Gasse')
    griffe = TEILE.k2_gather_subobject_data_for_instance(akteur)
    angaben = unreal.AddNewSubobjectParams()
    angaben.set_editor_property('parent_handle', griffe[0])
    angaben.set_editor_property('new_class', unreal.HierarchicalInstancedStaticMeshComponent)
    griff, grund = TEILE.add_new_subobject(angaben)
    hilfe = unreal.SubobjectDataBlueprintFunctionLibrary
    teil = hilfe.get_associated_object(hilfe.get_data(griff))
    if not teil:
        raise RuntimeError(f'{name}: {grund}')
    teil.set_editor_property('static_mesh', netz)
    teil.set_editor_property('mobility', unreal.ComponentMobility.STATIC)
    if name.startswith(OHNE_KOLLISION):
        teil.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    lagen = []
    for o in orte:
        t = unreal.Transform()
        t.translation = unreal.Vector(o[0], o[1], o[2])
        t.rotation = unreal.Quat(o[3], o[4], o[5], o[6])
        t.scale3d = unreal.Vector(o[7], o[8], o[9])
        lagen.append(t)
    teil.add_instances(lagen, False, True)


def licht():
    null = unreal.Vector(0, 0, 0)
    # Nachmittagssonne schraeg in die Gasse, wie auf den Blender-Bildern (Azimut 268 Grad, Hoehe 50 Grad)
    sonne = AKTEURE.spawn_actor_from_class(unreal.DirectionalLight, null, unreal.Rotator(roll=0, pitch=-50, yaw=-88))
    c = sonne.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
    c.set_editor_property('intensity', 75000.0)
    c.set_editor_property('use_temperature', True)
    c.set_editor_property('temperature', 5200.0)
    c.set_editor_property('atmosphere_sun_light', True)
    AKTEURE.spawn_actor_from_class(unreal.SkyAtmosphere, null)
    himmel = AKTEURE.spawn_actor_from_class(unreal.SkyLight, null).get_component_by_class(unreal.SkyLightComponent)
    himmel.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
    himmel.set_editor_property('real_time_capture', True)
    AKTEURE.spawn_actor_from_class(unreal.VolumetricCloud, null)
    dunst = AKTEURE.spawn_actor_from_class(unreal.ExponentialHeightFog, null).get_component_by_class(unreal.ExponentialHeightFogComponent)
    dunst.set_editor_property('fog_density', 0.012)
    bild = AKTEURE.spawn_actor_from_class(unreal.PostProcessVolume, null)
    bild.set_editor_property('unbound', True)
    e = bild.get_editor_property('settings')
    for n, w in (('auto_exposure_min_brightness', 8.0), ('auto_exposure_max_brightness', 14.0), ('motion_blur_amount', 0.35), ('vignette_intensity', 0.3)):
        e.set_editor_property('override_' + n, True)
        e.set_editor_property(n, w)
    bild.set_editor_property('settings', e)


def main():
    with open(os.path.join(DATEN, 'aufstellung.json'), encoding='utf-8') as f:
        auf = json.load(f)
    with open(os.path.join(DATEN, 'orte.json'), encoding='utf-8') as f:
        orte = json.load(f)
    daten_kopieren()
    with unreal.ScopedSlowTask(len(auf['gruppen']) + len(auf['orte']) * 2, 'Alexandria wird aufgebaut') as balken:
        balken.make_dialog(True)
        for g in auf['gruppen']:
            balken.enter_progress_frame(1, 'Importiere ' + g)
            importieren(g)
        netze = netze_finden(set(auf['orte']))
        fehlt = sorted(set(auf['orte']) - set(netze))
        if fehlt:
            raise RuntimeError(f'{len(fehlt)} Netze fehlen nach dem Import, z. B. {fehlt[:8]}')
        achsen_pruefen(netze, auf['masse_m'])
        for n, m in netze.items():
            balken.enter_progress_frame(1, 'Einstellen ' + n)
            netz_einstellen(n, m, auf['dreiecke'][n])
        # Feste Namen fuer den Spielcode
        rollen = {'Tuktuk': next(n for n in netze if n.startswith('SM_TUKTUK_')), 'Karim': 'SM_P_karim_fahrer', 'Fahrgast': 'SM_P_mann5', 'Wartender': 'SM_P_mann4'}
        for neu, alt in rollen.items():
            pfad = f'{ZIEL}/Spiel/{neu}'
            if not EAL.does_asset_exist(pfad):
                EAL.duplicate_loaded_asset(netze[alt], pfad)
                EAL.save_asset(pfad, False)
        if EAL.does_asset_exist(KARTE):
            LEVEL.load_level(KARTE)
            AKTEURE.destroy_actors([a for a in AKTEURE.get_all_level_actors() if not isinstance(a, (unreal.WorldSettings, unreal.Brush))])
        else:
            LEVEL.new_level(KARTE)
        for n, liste in auf['orte'].items():
            balken.enter_progress_frame(1, 'Stelle auf ' + n)
            if not n.startswith(SPIELER):
                hinstellen(n, netze[n], liste)
    licht()
    x, y, z, gier = orte['start']
    AKTEURE.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x, y, z + 110), unreal.Rotator(roll=0, pitch=0, yaw=gier))
    LEVEL.save_current_level()
    meldung(f"fertig: {len(auf['orte'])} Bauteile, {sum(len(v) for v in auf['orte'].values())} Kopien. Jetzt auf Play druecken.")


if __name__ == '__main__':
    main()
