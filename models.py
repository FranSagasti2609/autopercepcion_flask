import json, os, uuid

class Criterio:
    def __init__(self, texto: str):
        self.texto = texto

    def to_dict(self):
        return {"texto": self.texto}

class Escala:
    def __init__(self, opciones: dict = None):
        self.opciones = opciones or {}

    def add_opcion(self, texto: str, valor: int):
        self.opciones[texto] = valor

    def to_dict(self):
        return self.opciones

class Formula:
    def __init__(self, tipo: str = "directa"):
        self.tipo = tipo

    def calcular(self, respuestas: dict, escala: dict):
        if self.tipo == "directa":
            return sum(respuestas.values())
        elif self.tipo == "inversa":
            max_val = max(escala.values())
            return sum(max_val + 5 - v for v in respuestas.values())
        else:
            return sum(respuestas.values())

class Cuestionario:
    def __init__(self, criterios=None, escala=None, formula=None):
        self.id = str(uuid.uuid4())[:6]
        self.criterios = criterios or []
        self.escala = escala or Escala()
        self.formula = formula or Formula()

    def add_criterio(self, criterio: Criterio):
        self.criterios.append(criterio)

    def calcular_puntaje(self, respuestas: dict):
        return self.formula.calcular(respuestas, self.escala.to_dict())

    def to_dict(self):
        return {
            "id": self.id,
            "criterios": [c.to_dict() for c in self.criterios],
            "escala": self.escala.to_dict(),
            "formula": self.formula.tipo
        }

class GestorCuestionarios:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)

    def guardar(self, cuestionario: Cuestionario):
        filename = os.path.join(self.data_dir, f"{cuestionario.id}.json")
        with open(filename, "w") as f:
            json.dump(cuestionario.to_dict(), f, indent=4)

    def cargar(self, quiz_id: str):
        filename = os.path.join(self.data_dir, f"{quiz_id}.json")
        with open(filename, "r") as f:
            data = json.load(f)
        criterios = [Criterio(c["texto"]) for c in data["criterios"]]
        escala = Escala(data["escala"])
        formula = Formula(data["formula"])
        q = Cuestionario(criterios, escala, formula)
        q.id = data["id"]
        return q
