# MeshLiscia - add-in per Autodesk Fusion
# Converte una mesh (STL/OBJ/3MF) in corpo solido con superfici lisce:
#   1) Genera gruppi di facce (metodo Accurato)
#   2) Converti mesh (metodo Prismatico) -> piani, cilindri, coni, tori
import adsk.core, adsk.fusion, traceback, os

CMD_CONV_ID = 'MeshLiscia_Converti'
CMD_IMP_ID = 'MeshLiscia_Importa'
PANELS_CONV = ['ParaMeshModifyPanel', 'SolidModifyPanel']
PANELS_IMP = ['ParaMeshCreatePanel']

_handlers = []

_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'MeshLiscia_log.txt')


def log(msg):
    try:
        import datetime
        with open(_LOG, 'a', encoding='utf-8') as f:
            f.write('{} {}\n'.format(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), msg))
    except:
        pass


def _app():
    return adsk.core.Application.get()


def _design():
    d = adsk.fusion.Design.cast(_app().activeProduct)
    if not d:
        raise RuntimeError('Apri un progetto di Fusion (area Progettazione).')
    if d.designType != adsk.fusion.DesignTypes.ParametricDesignType:
        raise RuntimeError('Il progetto deve essere parametrico (cronologia attiva).')
    return d


def converti_liscio(mesh_body, nascondi_mesh=True):
    """Converte un MeshBody in corpo B-Rep liscio. Ritorna i corpi creati."""
    native = mesh_body.nativeObject if mesh_body.nativeObject else mesh_body
    comp = native.parentComponent
    nome = native.name
    feats = comp.features

    fg = feats.meshGenerateFaceGroupsFeatures
    fgi = fg.createInput(native)
    fgi.meshGenerateFaceGroupsMethodType = \
        adsk.fusion.MeshGenerateFaceGroupsMethodTypes.AccurateGenerateFaceGroupsType
    fg.add(fgi)

    mb = native if native.isValid else comp.meshBodies.itemByName(nome)

    mc = feats.meshConvertFeatures
    ci = mc.createInput([mb])
    ci.meshConvertMethodType = adsk.fusion.MeshConvertMethodTypes.PrismaticMeshConvertMethodType
    f = mc.add(ci)

    if nascondi_mesh:
        mb = mb if mb.isValid else comp.meshBodies.itemByName(nome)
        if mb:
            mb.isLightBulbOn = False
    return [f.bodies.item(i) for i in range(f.bodies.count)]


def _spiega_errore(e):
    """Testo chiaro per l'errore di licenza; altrimenti l'errore originale."""
    t = str(e)
    if 'No rights for mesh conversion' in t:
        return ('la tua licenza di Fusion non include la conversione Prismatica '
                '(serve abbonamento a pagamento, Education o Startup; non è disponibile '
                'con la licenza per uso personale). I gruppi di facce sono stati generati, '
                'ma la mesh non è stata convertita.\n'
                '   your Fusion licence does not include Prismatic mesh conversion '
                '(paid, Education or Startup licence required).')
    return t


def _riepilogo(corpi):
    righe = []
    for b in corpi:
        righe.append('{}: {} facce, solido={}, volume {:.3f} cm³'.format(
            b.name, b.faces.count, b.isSolid, b.volume))
    return '\n'.join(righe)


# ---------- Comando: converti mesh selezionate ----------
class ConvCreated(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        log('Converti: finestra aperta')
        try:
            cmd = args.command
            inputs = cmd.commandInputs
            sel = inputs.addSelectionInput('mesh', 'Mesh', 'Seleziona i corpi mesh da convertire')
            sel.addSelectionFilter('MeshBodies')
            sel.setSelectionLimits(1, 0)
            inputs.addBoolValueInput('nascondi', 'Nascondi mesh originale', True, '', True)
            h = ConvExecute()
            cmd.execute.add(h)
            _handlers.append(h)
        except:
            _app().userInterface.messageBox('Errore:\n' + traceback.format_exc())


class ConvExecute(adsk.core.CommandEventHandler):
    def notify(self, args):
        ui = _app().userInterface
        try:
            _design()
            inputs = args.command.commandInputs
            sel = inputs.itemById('mesh')
            nascondi = inputs.itemById('nascondi').value
            meshes = [sel.selection(i).entity for i in range(sel.selectionCount)]
            log('Converti: OK premuto, mesh selezionate={}'.format(len(meshes)))
            corpi, errori = [], []
            for m in meshes:
                nome = m.name
                try:
                    corpi += converti_liscio(m, nascondi)
                    log('Converti: {} convertita'.format(nome))
                except Exception as e:
                    log('Converti: ERRORE su {}:\n{}'.format(nome, traceback.format_exc()))
                    errori.append('{}: {}'.format(nome, _spiega_errore(e)))
            msg = _riepilogo(corpi)
            if errori:
                msg += '\n\nNon convertite:\n' + '\n'.join(errori)
            ui.messageBox(msg or 'Nessun corpo creato.', 'Mesh liscia')
        except Exception as e:
            log('ERRORE comando:\n' + traceback.format_exc())
            ui.messageBox(str(e), 'Mesh liscia')


# ---------- Comando: importa STL e converti ----------
class ImpCreated(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        try:
            h = ImpExecute()
            args.command.execute.add(h)
            _handlers.append(h)
            args.command.isAutoExecute = True
        except:
            _app().userInterface.messageBox('Errore:\n' + traceback.format_exc())


class ImpExecute(adsk.core.CommandEventHandler):
    def notify(self, args):
        log('Importa: avviato')
        ui = _app().userInterface
        try:
            d = _design()
            dlg = ui.createFileDialog()
            dlg.title = 'Scegli i file mesh'
            dlg.filter = 'Mesh (*.stl;*.obj;*.3mf)'
            dlg.isMultiSelectEnabled = True
            if dlg.showOpen() != adsk.core.DialogResults.DialogOK:
                return
            unita = adsk.fusion.MeshUnits.MillimeterMeshUnit
            comp = d.activeComponent
            corpi, errori = [], []
            for path in dlg.filenames:
                try:
                    lst = comp.meshBodies.add(path, unita)
                    for i in range(lst.count):
                        mb = lst.item(i)
                        mb.name = os.path.splitext(os.path.basename(path))[0]
                        corpi += converti_liscio(mb, True)
                except Exception as e:
                    log('Importa: ERRORE su {}:\n{}'.format(path, traceback.format_exc()))
                    errori.append('{}: {}'.format(os.path.basename(path), _spiega_errore(e)))
            msg = _riepilogo(corpi)
            if errori:
                msg += '\n\nNon convertiti:\n' + '\n'.join(errori)
            ui.messageBox(msg or 'Nessun corpo creato.', 'Mesh liscia')
        except Exception as e:
            log('ERRORE comando:\n' + traceback.format_exc())
            ui.messageBox(str(e), 'Mesh liscia')


def _aggiungi(cmd_id, nome, tip, created_cls, pannelli):
    ui = _app().userInterface
    cd = ui.commandDefinitions.itemById(cmd_id)
    if cd:
        cd.deleteMe()
    cd = ui.commandDefinitions.addButtonDefinition(cmd_id, nome, tip, '')
    h = created_cls()
    cd.commandCreated.add(h)
    _handlers.append(h)
    for pid in pannelli:
        p = ui.allToolbarPanels.itemById(pid)
        log('pannello {}: {}'.format(pid, 'trovato' if p else 'NON trovato'))
        if p and not p.controls.itemById(cmd_id):
            p.controls.addCommand(cd).isPromoted = True


def _rimuovi(cmd_id, pannelli):
    ui = _app().userInterface
    for pid in pannelli:
        p = ui.allToolbarPanels.itemById(pid)
        if p:
            c = p.controls.itemById(cmd_id)
            if c:
                c.deleteMe()
    cd = ui.commandDefinitions.itemById(cmd_id)
    if cd:
        cd.deleteMe()


def run(context):
    log('run() avviato, context={}'.format(context))
    try:
        _aggiungi(CMD_CONV_ID, 'Mesh → Solido liscio',
                  'Converte la mesh selezionata in un corpo solido con superfici lisce '
                  '(gruppi di facce accurati + conversione prismatica).',
                  ConvCreated, PANELS_CONV)
        _aggiungi(CMD_IMP_ID, 'Importa mesh liscia',
                  'Importa uno o più STL/OBJ/3MF (in mm) e li converte subito in corpi solidi lisci.',
                  ImpCreated, PANELS_IMP)
        log('run() completato: pulsanti creati')
    except:
        log('ERRORE in run():\n' + traceback.format_exc())
        _app().userInterface.messageBox('MeshLiscia - errore all\'avvio:\n' + traceback.format_exc())


def stop(context):
    log('stop() chiamato, context={}'.format(context))
    try:
        _rimuovi(CMD_CONV_ID, PANELS_CONV)
        _rimuovi(CMD_IMP_ID, PANELS_IMP)
    except:
        pass
