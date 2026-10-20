# Cryptography

Librería de primitivas criptográficas implementadas desde cero en Python, siguiendo estándares RFC y buenas prácticas de seguridad. Actualmente incluye **I2OSP** y el cálculo del **módulo RSA** con validación criptográfica completa.

---

## Requisitos

- Python 3.10+
- [Pixi](https://prefix.dev/docs/pixi/overview) (gestor de entornos)

---

## Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/josuehormigabenitez22-cmd/Cryptography.git
cd Cryptography
```

### 2. Instalar el entorno con Pixi

```bash
pixi install
```

Pixi lee el `pixi.toml` e instala automáticamente Python y todas las dependencias (incluido `pytest`).

### 3. Verificar que todo funciona

```bash
pixi run test
```

Deberías ver todos los tests en verde.

---

## Estructura del proyecto

```
Cryptography/
├── pixi.toml
├── README.md
└── src/
    ├── I2OSP/
    │   ├── __init__.py        # re-exporta i2osp, InvalidInputError, IntegerTooLargeError
    │   └── I2OSP.py           # implementación
    ├── RSA/
    │   ├── __init__.py        # re-exporta compute_n, RSAKeyError
    │   └── compute_n.py       # implementación
    └── tests/
        ├── conftest.py        # añade src/ al sys.path
        ├── I2OSP_test.py      # 26 tests para I2OSP
        └── RSA_test.py        # 38 tests para RSA
```

---

## Módulos

### `I2OSP` — Integer-to-Octet-String Primitive

Convierte un entero no negativo a una cadena de bytes de longitud fija en formato big-endian. Definido en [RFC 8017, sección 4.1](https://datatracker.ietf.org/doc/html/rfc8017#section-4.1).

```python
from I2OSP import i2osp, InvalidInputError, IntegerTooLargeError

result = i2osp(x=255, xLen=2)
# → b'\x00\xff'

result = i2osp(0xDEADBEEF, 4)
# → b'\xde\xad\xbe\xef'
```

#### Parámetros

| Parámetro | Tipo  | Descripción                          |
|-----------|-------|--------------------------------------|
| `x`       | `int` | Entero no negativo a convertir       |
| `xLen`    | `int` | Longitud deseada del output en bytes |

#### Retorna

`bytes` — representación big-endian de longitud exacta `xLen`.

#### Excepciones

| Excepción             | Cuándo se lanza                                         |
|-----------------------|---------------------------------------------------------|
| `InvalidInputError`   | `x` o `xLen` no son `int`, son `bool`, o tienen valor inválido (`x < 0`, `xLen <= 0`) |
| `IntegerTooLargeError`| `x` no cabe en `xLen` bytes                            |

#### Validaciones implementadas

- `x` y `xLen` deben ser `int` estricto (se rechaza `bool`, `float`, `str`, `None`)
- `xLen` debe ser positivo
- `x` debe ser no negativo
- `x` no puede superar `256^xLen - 1`

---

### `RSA.compute_n` — Cálculo del módulo RSA

Calcula el módulo RSA `n = p × q` aplicando validaciones criptográficas completas sobre los factores primos.

```python
from RSA import compute_n, RSAKeyError

n = compute_n(p, q)
```

#### Parámetros

| Parámetro | Tipo  | Descripción                           |
|-----------|-------|---------------------------------------|
| `p`       | `int` | Primer factor primo (mínimo 512 bits) |
| `q`       | `int` | Segundo factor primo (mínimo 512 bits)|

#### Retorna

`int` — módulo RSA `n = p × q` de mínimo 1024 bits.

#### Excepciones

| Excepción     | Cuándo se lanza                                              |
|---------------|--------------------------------------------------------------|
| `RSAKeyError` | Cualquier fallo de validación (tipo, valor, tamaño, primalidad, proximidad) |

#### Validaciones implementadas

| # | Validación | Motivo de seguridad |
|---|-----------|---------------------|
| 1 | `p` y `q` deben ser `int` (no `bool`) | Evitar coerciones implícitas |
| 2 | `p`, `q` > 1 y distintos | `p == q` hace `n` factorizable trivialmente |
| 3 | `p`, `q` >= 512 bits cada uno | Primos pequeños son inseguros independientemente del tamaño de `n` |
| 4 | Test de primalidad Miller-Rabin (40 rondas) | P(falso positivo) < 2⁻⁸⁰ |
| 5 | `\|p - q\|` >= 256 bits | Distancia pequeña → factorización de Fermat trivial |
| 6 | `n` >= 1024 bits | Mínimo recomendado por NIST para RSA |

#### Test de primalidad: Miller-Rabin probabilístico

```python
from RSA.compute_n import _miller_rabin

_miller_rabin(104729)          # → True  (primo)
_miller_rabin(561)             # → False (número de Carmichael, compuesto)
_miller_rabin(n, rounds=40)    # rounds controla P(error) ≤ (1/4)^rounds
```

Usa `secrets.randbelow()` para las bases aleatorias, garantizando que un atacante no pueda predecirlas y construir un compuesto que engañe al test.

| Rondas | P(falso positivo) | Uso recomendado          |
|--------|-------------------|--------------------------|
| 20     | < 2⁻⁴⁰           | Mínimo aceptable         |
| 40     | < 2⁻⁸⁰           | Estándar criptográfico ✅ |
| 64     | < 2⁻¹²⁸          | Paranoico, innecesario   |

---

## Tests

```bash
# Ejecutar todos los tests
pixi run test

# Parar al primer fallo
pixi run test-stop

# Solo un módulo concreto
pixi run pytest src/tests/I2OSP_test.py -v
pixi run pytest src/tests/RSA_test.py -v

# Solo una clase concreta
pixi run pytest src/tests/RSA_test.py::TestMillerRabinSmall -v
```

### Cobertura de tests

#### I2OSP (26 tests)

| Clase                  | Qué verifica                                      |
|------------------------|---------------------------------------------------|
| `TestValidCases`       | Conversiones correctas y formato del output       |
| `TestInvalidTypeX`     | Rechaza `str`, `float`, `None`, `bool` en `x`    |
| `TestInvalidTypeXLen`  | Rechaza `str`, `float`, `None`, `bool` en `xLen` |
| `TestInvalidValues`    | Rechaza negativos y `xLen <= 0`                  |
| `TestOverflow`         | Detecta `x` demasiado grande para `xLen`         |

#### RSA (38 tests)

| Clase                    | Qué verifica                                          |
|--------------------------|-------------------------------------------------------|
| `TestMillerRabinSmall`   | Valores pequeños, primos conocidos, números de Carmichael |
| `TestMillerRabinLarge`   | Primos reales de 512 bits, composites grandes         |
| `TestMillerRabinRounds`  | Parámetro `rounds` funciona correctamente             |
| `TestComputeNInvalidTypes` | Rechaza tipos inválidos en `p` y `q`               |
| `TestComputeNInvalidValues` | Rechaza cero, uno, negativos, `p == q`            |
| `TestComputeNWeakSize`   | Rechaza primos con menos de 512 bits                  |
| `TestComputeNNotPrime`   | Rechaza composites de 512+ bits                       |
| `TestComputeNProximity`  | Verifica distancia mínima entre `p` y `q`            |
| `TestComputeNValid`      | Output correcto, tipo, tamaño, determinismo           |

---

## `pixi.toml` de referencia

```toml
[project]
name = "cryptography"
channels = ["conda-forge"]
platforms = ["win-64", "linux-64", "osx-arm64"]

[dependencies]
python = ">=3.10"

[pypi-dependencies]
pytest = ">=8.0"

[tasks]
test      = "pytest src/tests/ -v"
test-stop = "pytest src/tests/ -v -x"

[tool.pytest.ini_options]
pythonpath = ["src"]
```

---

## Decisiones de diseño

**¿Por qué rechazar `bool`?**
En Python `bool` es subclase de `int`, por lo que `isinstance(True, int)` devuelve `True`. Sin guardia explícita, `i2osp(True, 1)` o `compute_n(True, q)` se ejecutarían silenciosamente con valores `0` o `1`, produciendo resultados incorrectos sin ningún aviso.

**¿Por qué `secrets` y no `random`?**
`random` es predecible. Un atacante que conozca la semilla puede construir un compuesto que supere todas las rondas de Miller-Rabin. `secrets` usa `os.urandom()` que es criptográficamente seguro e impredecible.

**¿Por qué verificar `|p - q|`?**
Si `p` y `q` son muy cercanos, `n ≈ p²` y la factorización de Fermat encuentra `p` en muy pocas iteraciones partiendo de `√n`. El umbral de 256 bits asegura que la distancia es suficientemente grande.