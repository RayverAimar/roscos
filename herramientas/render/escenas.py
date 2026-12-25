"""Qué piezas lleva cada imagen: (tejido, expresión sobre el nombre del atlas). El foco es lo que se encuadra."""
CRANEO = r'^(frontal bone|occipital bone|sphenoid bone|ethmoid|vomer|(left|right) (parietal bone|temporal bone|maxilla|nasal bone|zygomatic bone|inferior nasal concha))$'
GIROS = r'gyrus|occipital lobe|precuneus|straight gyrus|insula$'
TRONCO = r'^(pons|medulla oblongata|midbrain|peduncle of midbrain)$'
VERT = r'(cervical|thoracic|lumbar) vertebra$|^atlas$|^axis$'
DISCO = r'^intervertebral disk'
COSTILLA = r' rib$|costal cartilage$|sternum$|manubrium|xiphoid'
PIEL = r'^skin$'
PULMON = r'lobe of (left |right )?lung$'
CORAZON = r'^wall of heart$'
GRANDES = r'^(arch of aorta|ascending aorta|descending aorta|pulmonary artery|pulmonary vein|superior vena cava|inferior vena cava|brachiocephalic artery)$'
CORONARIA = r'coronary artery$|cardiac vein|veins of left ventricle'
MANO = r'(left) (scaphoid|lunate|triquetral|pisiform|trapezium|trapezoid|capitate|hamate)$'
E = {}
def e(k, foco, *capas, **o): E[k] = dict(foco=foco, capas=capas, **o)

BRAZO = r'^left (humerus|radius|ulna|scapula|clavicle)$'
PIE = r'^left (calcaneus|cuboid bone|navicular|.*cuneiform bone)$|navicular bone of left foot|metatarsal bone of left|(left .*metatarsal)|phalan.*(toe).*left|left.*toe|phalanx of left .*toe'
PIERNA = r'^left (femur|tibia|patella)$'
OJOS = r'^eyeball$'
e('facil/c', 'corazon', ('corazon', CORAZON), ('arteria', r'^(arch of aorta|ascending aorta|brachiocephalic artery)$'), ('azul', r'^(pulmonary artery|superior vena cava)$'), ('rosa', r'^pulmonary vein$'), ('arteriaf', CORONARIA), vista=(.35, -1, .12), zoom=.86, recorta=(r'^pulmonary (artery|vein)$|vena cava|aorta|brachiocephalic', 1.0))
e('facil/e', 'estomago', ('estomago', r'^stomach$'), ('esofago', r'^esophagus$'), ('tenue', r'^duodenum$'), ('piel', PIEL), ('huesof', COSTILLA + '|' + VERT), vista=(.12, -1, .05), zoom=.5)
e('facil/g', 'laringe', ('foco', r'^(thyroid cartilage|trachea)$'), ('estomago', r'^esophagus$'), ('hueso', r'^(hyoid bone)$'), ('huesof', CRANEO + '|^mandible$|cervical vertebra$|^atlas$|^axis$'), ('piel', PIEL), vista=(-1, -.55, .05), zoom=.36)
e('facil/i', 'intestino', ('intestino', r'^(jejunum|ileum)$'), ('colon', r'^(colon|rectum|appendix)$|taenia'), ('piel', PIEL), vista=(0, -1, .05), zoom=.8)
e('facil/p', 'pulmon', ('pulmon', PULMON), ('cartilago', r'^(trachea|bronchus)$'), ('piel', PIEL), vista=(.1, -1, .05), zoom=.85)
e('facil/q', 'dientes', ('mandibula', r'^mandible$'), ('hueso', CRANEO), ('diente', r'tooth|incisor|canine|molar'), foco2=r'^mandible$|^frontal bone$|^occipital bone$', vista=(.75, -1, .02), zoom=.88)
e('facil/v', 'vejiga', ('vejiga', r'^urinary bladder$'), ('rinonf', r'^(left|right) kidney$'), ('tenue', r'^(left|right) ureter$'), ('huesof', r'^sacrum$|hip bone$|lumbar vertebra$'), ('piel', PIEL), vista=(.15, -1, .12), zoom=.27)
e('medio/a', 'arterias', ('arteria', r'arter(y|ies)$|aorta$|artery'), ('corazonf', CORAZON), ('huesof', CRANEO + '|^mandible$|' + COSTILLA), ('piel', PIEL), foco2=r'^skin$', vista=(.1, -1, .03), zoom=1.45, corre=(0, 0, 2.9))
e('medio/b', 'biceps', ('musculo', r'head of left biceps brachii$'), ('hueso', BRAZO), ('piel', PIEL), vista=(.45, -1, .05), zoom=.85)
e('medio/c', 'cerebelo', ('foco', r'^cerebellum$'), ('cerebro', GIROS), ('tronco', TRONCO), foco2=GIROS + '|^cerebellum$', vista=(-1, .75, -.02), zoom=.9)
e('medio/d', 'diafragma', ('musculo', r'^diaphragm$'), ('huesof', COSTILLA + '|' + VERT), ('pulmonf', PULMON), vista=(.35, -1, .18), zoom=.62)
e('medio/e', 'esofago', ('foco2', r'^esophagus$'), ('estomago', r'^stomach$'), ('huesof', CRANEO + '|^mandible$|' + COSTILLA + '|' + VERT), ('piel', PIEL), vista=(.3, -1, .03), zoom=.68)
e('medio/h', 'higado', ('higado', r'^liver$'), ('vesicula', r'^gallbladder$'), ('tenue', r'^stomach$'), ('huesof', COSTILLA + '|' + VERT), ('piel', PIEL), vista=(-.15, -1, .05), zoom=.6)
e('medio/l', 'laringe', ('foco', r'^thyroid cartilage$'), ('cartilago', r'^trachea$'), ('hueso', r'^hyoid bone$'), ('huesof', r'^mandible$|cervical vertebra$|^atlas$|^axis$'), ('piel', PIEL), vista=(-.7, -1, .08), zoom=.26)
e('medio/ene', 'rinon', ('rinon', r'^(left|right) kidney$'), ('uretero', r'^(left|right) ureter$'), ('arteria', r'^descending aorta$|renal artery'), ('azul', r'^inferior vena cava$|renal vein'), ('huesof', COSTILLA + '|' + VERT), ('piel', PIEL), vista=(.1, -1, .05), zoom=.66)
e('medio/p', 'pancreas', ('foco2', r'^pancreas$'), ('tenue', r'^duodenum$'), ('estomagof', r'^stomach$'), ('bazof', r'^spleen$'), ('piel', PIEL), vista=(.05, -1, .1), zoom=.55)
e('medio/t', 'traquea', ('cartilago', r'^(trachea|bronchus|thyroid cartilage)$'), ('pulmonf', PULMON), ('piel', PIEL), vista=(.15, -1, .03), zoom=.8)
e('medio/u', 'ureter', ('uretero', r'^(left|right) ureter$'), ('rinon', r'^(left|right) kidney$'), ('vejiga', r'^urinary bladder$'), ('huesof', r'^sacrum$|hip bone$|lumbar vertebra$'), ('piel', PIEL), vista=(.12, -1, .05), zoom=.7)
e('medio/v', 'vertebra', ('hueso', r'^third lumbar vertebra$'), vista=(-.75, .9, .75), zoom=.86)
e('medio/x', 'torax', ('hueso', r' rib$|sternum$|manubrium|xiphoid|thoracic vertebra$'), ('cartilago', r'costal cartilage$'), ('pulmonf', PULMON), ('corazon', CORAZON), ('piel', PIEL), vista=(.35, -1, .05), zoom=.88)
e('medio/y', 'yugular', ('yugular', r'internal jugular vein$'), ('huesof', CRANEO + '|^mandible$|cervical vertebra$|^atlas$|^axis$|clavicle$'), ('piel', PIEL), foco2=r'^mandible$|^occipital bone$|internal jugular vein$', vista=(.9, -1, .02), zoom=1.12, extra='yugular')
e('medio/z', 'bazo', ('bazo', r'^spleen$'), ('estomagof', r'^stomach$'), ('rinonf', r'^left kidney$'), ('huesof', COSTILLA + '|' + VERT), ('piel', PIEL), vista=(1, -.12, .08), zoom=.46)
e('dificil/a', 'astragalo', ('huesoroj', r'^left talus$'), ('hueso', PIE + r'|^left (tibia|fibula)$'), ('piel', PIEL), foco2=r'^left (talus|calcaneus|cuboid bone|.*cuneiform bone)$', vista=(1, -.75, .25), zoom=.72)
e('dificil/b', 'bulbo', ('foco', r'^medulla oblongata$'), ('tronco', r'^(pons|midbrain|peduncle of midbrain)$'), ('cerebelof', r'^cerebellum$'), ('cerebrof', GIROS), foco2=r'^(pons|medulla oblongata|cerebellum)$', vista=(-1, -.5, 0), zoom=.62)
e('dificil/d', 'duodeno', ('foco2', r'^duodenum$'), ('estomagof', r'^stomach$'), ('pancreas', r'^pancreas$'), ('tenue', r'^(jejunum|ileum)$'), ('piel', PIEL), vista=(-.1, -1, .05), zoom=.48)
e('dificil/g', 'pineal', ('foco', r'^pineal body$'), ('cerebro', r'^right .*(gyrus|lobe|precuneus|gyri)|^right .*parietal|part of right superior temporal gyrus$'), ('talamo', r'^right thalamus$'), ('cerebelo', r'^cerebellum$'), ('tronco', TRONCO), foco2=r'^cerebellum$|thalamus$|^pons$|^medulla oblongata$', vista=(1, .3, .22), zoom=1.0)
e('dificil/h', 'hipocampo', ('foco', r'^left hippocampus$'), ('cerebro', r'^right .*(gyrus|lobe|precuneus|gyri)|^right .*parietal|part of right superior temporal gyrus$'), ('cerebelof', r'^cerebellum$'), ('tronco', TRONCO), foco2=GIROS, vista=(1, -.3, .12), zoom=.95)
e('dificil/i', 'insula', ('foco', r'^left insula$'), ('cerebro', r'^right .*(gyrus|lobe|precuneus)|^left (superior frontal gyrus|middle frontal gyrus|occipital lobe|cingulate gyrus|inferior temporal gyrus|angular gyrus|superior parietal.*|fusiform gyrus|parahippocampal gyrus)$|^orbital gyri'), ('cerebrof', r'^left (precentral gyrus|postcentral gyrus|supramarginal gyrus|middle temporal gyrus)$|part of left superior temporal gyrus$|left inferior frontal'), ('cerebelo', r'^cerebellum$'), ('tronco', TRONCO), foco2=GIROS, vista=(1, -.35, .1), zoom=.95)
e('dificil/ene', 'muneca', ('huesoroj', MANO), ('hueso', r'^left (radius|ulna)$|left.*metacarpal|metacarpal.*left|phalanx of left (?!.*toe)|left.*finger|left thumb'), ('piel', PIEL), vista=(0, -1, 0), zoom=.36, vista_auto='mano')
e('dificil/o', 'occipital', ('huesoroj', r'^occipital bone$'), ('hueso', CRANEO.replace('occipital bone|', '') + '|^mandible$'), foco2=r'^frontal bone$|^occipital bone$|^mandible$', vista=(-.75, 1, -.12), zoom=.88)
e('dificil/p', 'perone', ('huesoroj', r'^left fibula$'), ('hueso', PIERNA + '|' + PIE + r'|^left talus$'), ('piel', PIEL), vista=(.8, -1, .05), zoom=.82)
e('dificil/q', 'quiasma', ('foco', r'^optic chiasm$'), ('nervio', r'optic nerve$|optic tract$'), ('ojo', OJOS), ('cerebrof', GIROS), foco2=r'^optic chiasm$|optic nerve$|optic tract$|^eyeball$', vista=(-.2, -1, .8), zoom=.86, extra='quiasma')
e('dificil/s', 'sartorio', ('musculo', r'^left sartorius$'), ('musculof', r'^left (rectus femoris|vastus (lateralis|medialis|intermedius)|gracilis|adductor longus|adductor magnus)$'), ('hueso', PIERNA + r'|^left (fibula|hip bone)$|^sacrum$'), ('piel', PIEL), vista=(-.35, -1, .02), zoom=.8)
e('dificil/t', 'timo', ('foco2', r'lobe of thymus$'), ('corazonf', CORAZON), ('pulmonf', PULMON), ('cartilago', r'^trachea$'), ('piel', PIEL), vista=(.2, -1, .08), zoom=.42)
e('dificil/v', 'vomer', ('huesoroj', r'^vomer$'), ('hueso', CRANEO.replace('vomer|', '') + '|^mandible$'), ('diente', r'tooth|incisor|canine|molar'), foco2=r'^frontal bone$|^mandible$|^occipital bone$', corta=True, vista=(1, -.25, .03), zoom=.95)
e('dificil/w', 'wernicke', ('foco', r'^posterior part of left superior temporal gyrus$'), ('cerebro', GIROS), ('cerebelo', r'^cerebellum$'), ('tronco', TRONCO), foco2=GIROS, quita=r'^posterior part of left superior temporal gyrus$', vista=(1, -.15, .1), zoom=.95)
e('dificil/x', 'coccix', ('hueso', r'^sacrum$'), ('huesof', r'hip bone$|lumbar vertebra$'), ('piel', PIEL), vista=(.35, 1, .05), zoom=.6, extra='coccix')
e('dificil/y', 'yeyuno', ('foco2', r'^jejunum$'), ('tenue', r'^(ileum|duodenum)$'), ('estomagof', r'^stomach$'), ('colonf', r'^(colon|rectum)$'), ('piel', PIEL), vista=(.08, -1, .05), zoom=.62)
e('_oreja', 'oreja', ('hueso', r'^ear$'))
