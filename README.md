# RiskSignal — Riesgo calibrado de retraso logístico

> **ML-02 · ML/MLOps · AWS + GCP + Azure · Terraform**

Estado: **MVP local ejecutable**. La infraestructura está preparada para validación y plan; ningún recurso de nube se crea por defecto.

## El problema y el resultado

**Propósito:** Priorizar envíos con probabilidad calibrada, explicación y umbral basado en costo.

**Lo que sorprende en una entrevista:** Conecta la métrica del modelo con una decisión económica y documenta por qué se alerta cada envío.

Flujo funcional: `Histórico de envíos → Features → Entrenar → Calibrar → Elegir umbral → Explicar → Riesgo accionable`.

## Demo local en menos de cinco minutos

Requisitos: Python 3.12+ y PowerShell 7 o Windows PowerShell. Docker es opcional.

```powershell
git clone <URL-PENDIENTE>
cd risksignal-multicloud
./scripts/bootstrap.ps1
./scripts/test.ps1
./scripts/demo.ps1
```

La demo escribe resultados reproducibles en `artifacts/`. No usa credenciales, APIs de pago ni servicios cloud. Una ejecución de referencia ya versionada está en [`docs/demo/sample-output`](docs/demo/sample-output).

También funciona de forma directa:

```powershell
$env:PYTHONPATH = "src"
python -m risksignal --input data/sample --output artifacts
python -m pytest -q
```

## Arquitectura portable

![Arquitectura portable](diagrams/rendered/portable.png)

Fuente editable: [Mermaid](diagrams/src/portable.mmd) · [SVG vectorial](diagrams/rendered/portable.svg).

El dominio bajo `src/risksignal` no importa SDKs cloud. Los futuros adaptadores implementan los mismos puertos y conservan el mismo contrato de entrada/salida.

## Ejecución local

![Flujo local](diagrams/rendered/local.png)

Fuente editable: [Mermaid](diagrams/src/local.mmd) · [SVG vectorial](diagrams/rendered/local.svg).

El dataset incluido es pequeño, sintético y versionado. Los tests cubren el comportamiento decisivo del producto, no solamente que el proceso termine.

## AWS

![Arquitectura AWS](diagrams/rendered/aws.png)

Fuente editable: [Mermaid](diagrams/src/aws.mmd) · [SVG vectorial](diagrams/rendered/aws.svg).

```powershell
./scripts/preflight.ps1 -Cloud aws
Copy-Item infra/aws/environments/demo/terraform.tfvars.example infra/aws/environments/demo/terraform.tfvars
./scripts/terraform-plan.ps1 -Cloud aws
# Solo después de revisar el plan: terraform -chdir=infra/aws apply tfplan
```

Recursos reales permanecen apagados con `enable_cloud_resources = false`. Configuración pendiente: cuenta, región, identidad OIDC, backend remoto, presupuesto y validación del servicio administrado específico.

## GCP

![Arquitectura GCP](diagrams/rendered/gcp.png)

Fuente editable: [Mermaid](diagrams/src/gcp.mmd) · [SVG vectorial](diagrams/rendered/gcp.svg).

```powershell
./scripts/preflight.ps1 -Cloud gcp
Copy-Item infra/gcp/environments/demo/terraform.tfvars.example infra/gcp/environments/demo/terraform.tfvars
./scripts/terraform-plan.ps1 -Cloud gcp
# Solo después de revisar el plan: terraform -chdir=infra/gcp apply tfplan
```

Recursos reales permanecen apagados. Configuración pendiente: proyecto, región, Workload Identity Federation, APIs, backend remoto y presupuesto.

## Azure

![Arquitectura Azure](diagrams/rendered/azure.png)

Fuente editable: [Mermaid](diagrams/src/azure.mmd) · [SVG vectorial](diagrams/rendered/azure.svg).

```powershell
./scripts/preflight.ps1 -Cloud azure
Copy-Item infra/azure/environments/demo/terraform.tfvars.example infra/azure/environments/demo/terraform.tfvars
./scripts/terraform-plan.ps1 -Cloud azure
# Solo después de revisar el plan: terraform -chdir=infra/azure apply tfplan
```

Recursos reales permanecen apagados. Configuración pendiente: suscripción, tenant, región, federated credential, backend remoto, presupuesto y cuota.

## Qué crea Terraform hoy

Cada carpeta contiene proveedores fijados, variables, etiquetas, guardas de seguridad y una base de almacenamiento opcional. `terraform plan` usa `enable_cloud_resources=false`; por eso el primer plan es seguro y no crea nada. Los servicios gestionados del flujo completo están marcados como `PENDING_CLOUD_VALIDATION` en `docs/PENDING_CLOUD.md`.

## Evidencia y calidad

- `tests/`: pruebas unitarias del caso de negocio.
- `artifacts/`: resultados locales regenerables; no se versionan.
- `docs/demo/`: evidencia pequeña que sí puede mostrarse en GitHub.
- `diagrams/src/`: Mermaid editable.
- `diagrams/rendered/`: SVG exportado y visible en GitHub.
- `.github/workflows/ci.yml`: tests y `terraform fmt -check`, sin despliegue.

## GitFlow

`main` representa una versión demostrable; `develop` integra cambios; `feature/*`, `release/*` y `hotfix/*` tienen vida corta. Consulta [CONTRIBUTING.md](CONTRIBUTING.md). El repositorio local se inicializa con `main` y `develop`; el remoto se añadirá cuando se proporcione la URL.

## Seguridad y costos

No se versionan secretos ni credenciales. Los ejemplos usan nombres no sensibles. Antes de desplegar se debe configurar autenticación federada, alertas de presupuesto, límites de cuota, retención y un comando de destrucción verificado. No se afirma que una integración cloud esté probada hasta guardar evidencia real.

## Estado honesto

| Alcance | Estado |
|---|---|
| Pipeline y pruebas locales | `LOCAL_VERIFIED` después de ejecutar `scripts/test.ps1` |
| Diagramas Mermaid + SVG | Incluidos |
| Terraform estático | Incluido; se valida sin `apply` |
| Despliegue AWS/GCP/Azure | `PENDING_CLOUD_VALIDATION` |
| URL del repositorio | `PENDING_REMOTE` |

## Licencia y datos

Código preparado para publicarse bajo MIT cuando el propietario confirme el año/nombre legal. Los datos actuales son fixtures sintéticos; cualquier fuente pública futura debe registrarse con licencia y fecha de descarga.
