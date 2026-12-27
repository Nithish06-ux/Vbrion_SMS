// PDF document generation utility using PDFKit.
import PDFDocument from 'pdfkit';

export const createPdfBuffer = async (buildFn) =>
  new Promise((resolve, reject) => {
    const doc = new PDFDocument();
    const chunks = [];
    doc.on('data', (chunk) => chunks.push(chunk));
    doc.on('end', () => resolve(Buffer.concat(chunks)));
    doc.on('error', reject);
    buildFn(doc);
    doc.end();
  });
