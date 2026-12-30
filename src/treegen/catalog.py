"""Registro de contratos locales. Ninguna ruta de código procede del JSON."""
from dataclasses import dataclass
from importlib import import_module


@dataclass(frozen=True)
class Contract:
    suffix: str
    adapter: str
    production: str | None = None

    def schema(self, kind):
        suffix = '-' + self.suffix if self.suffix else ''
        return f'tree-{kind}{suffix}.schema.json'

    def producer(self):
        return import_module('.' + self.production, __package__) if self.production else None


CONTRACTS = {
    '1.0': Contract('', 'generate_blueprint'),
    '1.1': Contract('pine', 'generate_pine'),
    '1.2': Contract('painted-pine', 'generate_painted_pine'),
    '1.3': Contract('painted-oak', 'generate_painted_oak'),
    '1.4': Contract('crossed-oak', 'generate_crossed_oak'),
    '1.5': Contract('birch', 'generate_birch'),
    '1.6': Contract('willow', 'generate_willow'),
    '1.7': Contract('central-oak', 'generate_central_oak', 'oak_central_production'),
    '1.8': Contract('young-oak', 'generate_young_oak', 'oak_young_production'),
    '1.10': Contract('adaptive-oak', 'generate_young_oak', 'oak_adaptive_production'),
    '1.9': Contract('centenarian-oak', 'generate_centenarian_oak', 'oak_centenarian_production'),
}


def contract(version):
    if not isinstance(version, str) or version not in CONTRACTS:
        raise ValueError('Versión de contrato desconocida')
    return CONTRACTS[version]
