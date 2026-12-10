import copy

import numpy as np
import pytest
from run_benchmark import digest, dump, verify
from toxicity_benchmark import FrozenWeightPipeline, estimator, load_task, run_task

FORMULA = ['element_count', 'atom_count', 'other_atom_count'] + [
    f'formula_{e}_{kind}' for e in ['C','H','N','O','P','S','F','Cl','Br','I','B','Si']
    for kind in ['count','fraction']]


def fixture(folder, test_label=5):
    folder.mkdir()
    task = folder / 'endpoint'; task.mkdir()
    x = np.zeros((20,28));x[:,0]=np.arange(20);x[:12,0]=0
    y = np.array([0.]*12 + [10.]*4 + [float(test_label)]*4)
    rows = [{'row_id':str(i), 'full_key':'repeat' if i<12 else f'k{i}',
             'chemical_group':'repeat' if i<12 else f'g{i}', 'study':f's{i}', 'target':float(v)}
            for i,v in enumerate(y)]
    design={'task_id':'endpoint','endpoint':'endpoint','kind':'regression','condition':'current',
            'unit':'log10(mg/kg)','columns':FORMULA+['ref'], 'formula_columns':FORMULA,
            'reference_columns':['ref'],'rows':rows,'partitions':[
                {'fold':0,'protocol':'frozen','train':list(range(16)),'test':list(range(16,20)),
                 'inverse_compound_weight':True}]}
    np.savez_compressed(task/'features.npz',x=x,y=y)
    dump(task/'design.json',design);dump(folder/'design.json',{'tasks':['endpoint']})
    seal(folder)
    return design


def seal(folder):
    dump(folder/'manifest.json',{'products':{str(p.relative_to(folder)):digest(p)
         for p in folder.rglob('*') if p.is_file() and p.name!='manifest.json'}})


def test_pycaret_preserves_training_weights_and_ignores_test_outcomes(tmp_path):
    a,b=tmp_path/'a',tmp_path/'b';fixture(a,5);fixture(b,20)
    first,second=tmp_path/'first',tmp_path/'second'
    run_task(a,first,'endpoint',['dummy','ridge'])
    run_task(b,second,'endpoint',['dummy','ridge'])
    import csv
    rows_a=list(csv.DictReader((first/'endpoint/predictions.csv').open()))
    rows_b=list(csv.DictReader((second/'endpoint/predictions.csv').open()))
    assert [r['predicted'] for r in rows_a]==[r['predicted'] for r in rows_b]
    # Unweighted median is zero; inverse-compound weighted median is ten.
    assert {float(r['predicted']) for r in rows_a if r['model']=='dummy'}=={10.}
    assert len(rows_a)==12  # two formula models plus the matched descriptor forest
    verify(first/'endpoint')
    assert run_task(a,first,'endpoint',['dummy','ridge'])[1]=='reused'
    with pytest.raises(ValueError,match='different export'):
        run_task(a,first,'endpoint',['dummy'])


def test_export_hash_and_protected_group_guards(tmp_path):
    export=tmp_path/'export';design=fixture(export)
    changed=copy.deepcopy(design)
    changed['rows'][16]['chemical_group']='repeat'
    dump(export/'endpoint/design.json',changed);seal(export)
    with pytest.raises(ValueError,match='leakage'):
        load_task(export,'endpoint')
    (export/'endpoint/design.json').write_text('changed')
    with pytest.raises(ValueError,match='hash mismatch'):
        load_task(export,'endpoint')


def test_weight_pipeline_rejects_weights_for_other_rows():
    model=estimator('regression','dummy',FORMULA,np.array([1,2]),7,weights=np.ones(3))
    assert isinstance(model,FrozenWeightPipeline)
    import pandas as pd
    with pytest.raises(ValueError,match='weights differ'):
        model.fit(pd.DataFrame(np.ones((2,27)),columns=FORMULA),[1,2])
