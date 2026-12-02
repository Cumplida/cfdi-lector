// Tipos de cfdi-lector. Todo campo que el XML no trae llega como null; los montos son números.

export const VERSION: string;

export interface Aviso {
  /** VACIO, NO_ES_XML, NO_ES_CFDI, XML_MAL_FORMADO, CODIFICACION, DOCTYPE_IGNORADO, ENTIDAD_DESCONOCIDA,
   *  VERSION_NO_SOPORTADA, ESPACIO_DE_NOMBRES, FALTA_DATO, CLAVE_DESCONOCIDA, FECHA_INVALIDA, MONTO_INVALIDO,
   *  MONTO_CON_FORMATO, SIN_TIMBRE, UUID_INVALIDO, IMPUESTOS_SIN_RESUMEN, TOTAL_NO_CUADRA, SALDO_NO_CUADRA,
   *  VARIAS_NOMINAS, ENTRADA_INVALIDA, ERROR_INTERNO */
  codigo: string;
  mensaje: string;
  /** Ruta en el XML, por ejemplo «Comprobante/Conceptos/Concepto[2]/@Importe». Vacía si no aplica. */
  ruta: string;
}

export interface Impuesto {
  base: number | null;
  /** 001 ISR, 002 IVA, 003 IEPS */
  impuesto: string | null;
  tipoFactor: string | null;
  tasaOCuota: number | null;
  importe: number | null;
}

export interface ImpuestoCorto {
  impuesto: string | null;
  importe: number | null;
}

export interface Concepto {
  claveProdServ: string | null;
  noIdentificacion: string | null;
  cantidad: number | null;
  claveUnidad: string | null;
  unidad: string | null;
  descripcion: string | null;
  valorUnitario: number | null;
  importe: number | null;
  descuento: number | null;
  objetoImp: string | null;
  traslados: Impuesto[];
  retenciones: Impuesto[];
  cuentaPredial: string[];
  informacionAduanera: string[];
  aCuentaTerceros: { rfc: string | null; nombre: string | null; regimenFiscal: string | null; domicilioFiscal: string | null } | null;
}

export interface DocumentoPagado {
  idDocumento: string | null;
  serie: string | null;
  folio: string | null;
  monedaDR: string | null;
  equivalenciaDR: number | null;
  tipoCambioDR: number | null;
  metodoDePagoDR: string | null;
  numParcialidad: number | null;
  impSaldoAnt: number | null;
  impPagado: number | null;
  impSaldoInsoluto: number | null;
  objetoImpDR: string | null;
  traslados: Impuesto[];
  retenciones: Impuesto[];
}

export interface Pago {
  fechaPago: string | null;
  formaDePagoP: string | null;
  monedaP: string | null;
  tipoCambioP: number | null;
  monto: number | null;
  numOperacion: string | null;
  rfcEmisorCtaOrd: string | null;
  rfcEmisorCtaBen: string | null;
  traslados: Impuesto[];
  retenciones: ImpuestoCorto[];
  documentos: DocumentoPagado[];
}

export interface Pagos {
  version: string | null;
  totales: Record<string, number | null> | null;
  /** MontoTotalPagos (2.0), o la suma de los pagos en pesos (1.0). */
  montoTotal: number | null;
  pagos: Pago[];
}

export interface Nomina {
  version: string | null;
  tipoNomina: string | null;
  fechaPago: string | null;
  fechaInicialPago: string | null;
  fechaFinalPago: string | null;
  numDiasPagados: number | null;
  totalPercepciones: number | null;
  totalDeducciones: number | null;
  totalOtrosPagos: number | null;
  emisor: { curp: string | null; registroPatronal: string | null; rfcPatronOrigen: string | null } | null;
  receptor: Record<string, string | number | null> | null;
  percepciones: {
    totalSueldos: number | null;
    totalSeparacionIndemnizacion: number | null;
    totalJubilacionPensionRetiro: number | null;
    totalGravado: number | null;
    totalExento: number | null;
    lista: { tipoPercepcion: string | null; clave: string | null; concepto: string | null; importeGravado: number | null; importeExento: number | null }[];
  } | null;
  deducciones: {
    totalOtrasDeducciones: number | null;
    totalImpuestosRetenidos: number | null;
    lista: { tipoDeduccion: string | null; clave: string | null; concepto: string | null; importe: number | null }[];
  } | null;
  otrosPagos: { tipoOtroPago: string | null; clave: string | null; concepto: string | null; importe: number | null; subsidioCausado: number | null }[];
  incapacidades: { diasIncapacidad: number | null; tipoIncapacidad: string | null; importeMonetario: number | null }[];
  /** Suma de las deducciones de tipo 002 (ISR). */
  isrRetenido: number;
  subsidioCausado: number;
}

export interface Resumen {
  ivaTrasladado: number;
  /** Por tasa en porcentaje: «16», «8», «0». */
  ivaPorTasa: Record<string, { base: number; importe: number }>;
  ivaExentoBase: number | null;
  iepsTrasladado: number;
  /** Del nodo Impuestos y, en nómina, de las deducciones de tipo 002. */
  isrRetenido: number;
  ivaRetenido: number;
  iepsRetenido: number;
  impuestosLocalesTrasladados: number;
  impuestosLocalesRetenidos: number;
  totalTrasladados: number;
  totalRetenidos: number;
}

export interface Cfdi {
  /** true si el documento es un comprobante (aunque traiga avisos). */
  ok: boolean;
  version: string | null;
  tipoDeComprobante: string | null;
  serie: string | null;
  folio: string | null;
  fecha: string | null;
  formaPago: string | null;
  metodoPago: string | null;
  condicionesDePago: string | null;
  moneda: string | null;
  tipoCambio: number | null;
  exportacion: string | null;
  lugarExpedicion: string | null;
  noCertificado: string | null;
  subTotal: number | null;
  descuento: number | null;
  total: number | null;
  informacionGlobal: { periodicidad: string | null; meses: string | null; anio: string | null } | null;
  emisor: { rfc: string | null; nombre: string | null; regimenFiscal: string | null; facAtrAdquirente: string | null } | null;
  receptor: {
    rfc: string | null; nombre: string | null; usoCFDI: string | null; regimenFiscalReceptor: string | null;
    domicilioFiscalReceptor: string | null; residenciaFiscal: string | null; numRegIdTrib: string | null;
  } | null;
  relacionados: { tipoRelacion: string | null; uuid: string | null }[];
  conceptos: Concepto[];
  impuestos: { totalTrasladados: number | null; totalRetenidos: number | null; traslados: Impuesto[]; retenciones: ImpuestoCorto[] } | null;
  timbre: { version: string | null; uuid: string | null; fechaTimbrado: string | null; rfcProvCertif: string | null; noCertificadoSAT: string | null } | null;
  pagos: Pagos | null;
  nomina: Nomina | null;
  impuestosLocales: {
    version: string | null; totalRetenciones: number | null; totalTraslados: number | null;
    retenciones: { impuesto: string | null; tasa: number | null; importe: number | null }[];
    traslados: { impuesto: string | null; tasa: number | null; importe: number | null }[];
  } | null;
  /** Nombres de los complementos que trae, también los que no se leen. */
  complementos: string[];
  addenda: boolean;
  resumen: Resumen | null;
  avisos: Aviso[];
}

export function leerCfdi(entrada: string | ArrayBuffer | ArrayBufferView, opciones?: { lector?: 'propio' | 'navegador' }): Cfdi;
export const catalogos: Record<string, Record<string, string>>;
export function describir(catalogo: string, clave: string | null | undefined): string;
export const COLUMNAS: string[];
export function aFila(r: Cfdi, archivo?: string): string[];
export function formatoNumero(x: number | null | undefined): string;
export function csv(valores: string[]): string;
