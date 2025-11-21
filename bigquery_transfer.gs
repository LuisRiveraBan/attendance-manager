// Configuración de BigQuery
const PROJECT_ID = 'TU_PROYECTO_ID'; // Reemplazar con tu ID de proyecto de GCP
const DATASET_ID = 'TU_DATASET_ID'; // Reemplazar con tu ID de dataset
const TABLE_ID = 'TU_TABLA_ID'; // Reemplazar con el ID de tu tabla

// Habilitar el servicio de BigQuery
const bigquery = BigQuery;

function transferToBigQuery() {
  try {
    // Obtener la hoja activa
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
    const data = sheet.getDataRange().getValues();
    
    // Obtener los encabezados
    const headers = data[0];
    
    // Preparar los datos para BigQuery
    const rows = data.slice(1).map(row => {
      const record = {};
      headers.forEach((header, index) => {
        record[header] = row[index];
      });
      return record;
    });

    // Crear el job de carga
    const job = {
      configuration: {
        load: {
          destinationTable: {
            projectId: PROJECT_ID,
            datasetId: DATASET_ID,
            tableId: TABLE_ID
          },
          writeDisposition: 'WRITE_APPEND', // Añade los datos a la tabla existente
          sourceFormat: 'NEWLINE_DELIMITED_JSON'
        }
      }
    };

    // Convertir los datos a JSON
    const jsonData = rows.map(row => JSON.stringify(row)).join('\n');
    
    // Crear un blob con los datos
    const blob = Utilities.newBlob(jsonData, 'application/json');
    
    // Cargar los datos a BigQuery
    bigquery.Jobs.insert(job, PROJECT_ID, blob);
    
    // Mostrar mensaje de éxito
    SpreadsheetApp.getUi().alert('Datos transferidos exitosamente a BigQuery');
    
  } catch (error) {
    // Mostrar mensaje de error
    SpreadsheetApp.getUi().alert('Error al transferir datos: ' + error.toString());
  }
}

// Función para crear el menú en la hoja de cálculo
function onOpen() {
  const ui = SpreadsheetApp.getUi();
  ui.createMenu('BigQuery')
    .addItem('Transferir a BigQuery', 'transferToBigQuery')
    .addToUi();
} 