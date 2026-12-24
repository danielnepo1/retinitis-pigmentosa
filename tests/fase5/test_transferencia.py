import unittest
import numpy as np
from scripts.fase5 import rho, idua
from scripts.fase4.rho_dados import BASE, read, variant


class Transferencia(unittest.TestCase):
    def test_bloqueia_posicao_ate_sem_covariavel(self):
        pos = np.array([1, 1, 2, 3, 3])
        dev = np.array([True, False, False, False, True])
        other = np.array([False, True, True, True, True])
        np.testing.assert_equal(rho.external_mask(pos, dev, other), [False, False, True, False, False])

    def test_rotulo_externo_inacessivel(self):
        x = np.arange(9.).reshape(-1,1)
        y = x[:,0].copy()
        tr, te = np.arange(6), np.arange(6,9)
        expected = rho.external_fit(x, y, tr, te)
        y[te] = np.nan
        np.testing.assert_equal(rho.external_fit(x,y,tr,te), expected)
        with self.assertRaises(ValueError):
            rho.external_fit(x,y,tr,tr)

    def test_nulo_e_ausencia(self):
        x = np.eye(24)
        y = np.repeat(0.23,24)
        np.testing.assert_allclose(rho.external_fit(x,y,np.arange(12),np.arange(12,24)),.23)
        self.assertTrue(np.isnan(rho.logratio(1,0)))
        self.assertTrue(np.isnan(rho.logratio(-1,2)))
        self.assertEqual(rho.logratio(2,1),1)

    def test_duplicatas_de_posicao_no_reajuste(self):
        pos = np.array([1,2,2,3])
        tr = np.array([True, True, False, False])
        with self.assertRaises(ValueError):
            rho.refit(np.ones((4,3)),np.zeros(4),pos,tr,~tr)

    def test_conflito_publicado(self):
        matrix = read(rho.F4)
        seq = ''.join(r['troca'][0] for r in matrix[::19])
        with self.assertRaises(ValueError):
            variant("S131P",seq)
        self.assertEqual(variant("L131P",seq),"L131P")
        record, = [r for r in read(rho.OUT/"transducina.csv") if r["rotulo"]=="S131P"]
        self.assertFalse(record["k"] or record["T"])

    def test_teste_publicado(self):
        pairs = read(rho.OUT/"pares.csv")
        dev = {r["posicao"] for r in pairs if r["McKee"]}
        ext = [r for r in pairs if r["em_teste_externo"]=="1"]
        self.assertEqual(len(ext),102)
        self.assertFalse(dev & {r["posicao"] for r in ext})
        self.assertEqual(len({r["troca"] for r in pairs}),len(pairs))
        self.assertEqual(sum(float(r["Roushar"])<0 for r in ext),4)


class Retina(unittest.TestCase):
    def test_pareamento_regular_e_ausencia(self):
        def counts(n,k):
            return n,1e6,np.full(8,k),np.ones(8)
        data = {("X","total","Bipolares","a"):counts(45,3),
                ("X","total","Bipolares","b"):counts(100,0),
                ("X","total","Bipolares","d"):counts(30,80),
                ("X","total","Cones","a"):counts(40,7),
                ("X","total","Cones","b"):counts(20,0),
                ("X","total","Cones","c"):counts(50,99)}
        _, rows = idua.aggregate(data,20)
        for r in rows:
            self.assertEqual((r["pares"],r["ambos_zero"],r["acima"]),(2,1,1))
            self.assertEqual(r["mediana"],0.5)
        self.assertEqual(len(rows),8)
        self.assertFalse(idua.aggregate(data,21)[1])

    def test_escopo_controles_e_privacidade(self):
        self.assertFalse(any(r["gene"]=="IDUA" for r in read(BASE/"atlas-mutacional/cobertura.csv")))
        panel = read(idua.OUT/"variantes.csv")
        self.assertEqual(sum(r["tipo"]=="série" for r in panel),12)
        self.assertFalse(next(r for r in panel if r["id"]=="v5")["RSA_pct_WT"])
        rows = read(idua.OUT/"contrastes.csv")
        self.assertTrue(all(int(r["pares"]) >= 2 and "donor_id" not in r for r in rows))
        for gene, cell in (("RHO","Bastonetes"),("ARR3","Cones")):
            matches=[r for r in rows if (r["regiao"],r["minimo"],r["gene"],r["classe"])
                     == ("conjunto","20",gene,cell)]
            self.assertEqual(len(matches),2)
            self.assertTrue(all(r["acima"]==r["pares"] for r in matches))
