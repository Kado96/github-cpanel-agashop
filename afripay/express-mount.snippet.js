/**
 * Coller dans ton backend Express (Kaspersky / Kukasoko / Agashop / …)
 *
 * Prérequis npm: express dotenv
 * Module: jarvis-universal-afripay
 */
const path = require('path');
const express = require('express');
const {
  createAfriPayPayment,
  mountAfriPay,
} = require('E:/Application/jarvis-starter-kit/deliverables/application/jarvis-universal-afripay/src');

const app = express();

const afripay = createAfriPayPayment({
  frontendUrl: process.env.FRONTEND_URL,
  transactionsFile: path.join(__dirname, 'data', 'afripay-transactions.json'),
  getDownloadUrl: async (txn) =>
    process.env.PRODUCT_DOWNLOAD_URL || txn?.metadata?.downloadUrl || null,
  onSuccess: async (txn) => {
    // Kukasoko: valider commande / payer vendeur
    // Agashop: marquer order paid + stock
    // Kaspersky: envoyer licence + lien download
    console.log('[AfriPay] SUCCESS', txn.id, txn.payment_method);
  },
  onFailure: async (txn) => {
    console.log('[AfriPay] FAILED', txn.id);
  },
  sendEmailNotification: async (email, txnId, status, extra) => {
    // branche Nodemailer / n8n-gmail ici
    return { success: true };
  },
});

mountAfriPay(app, afripay, {
  prefix: '/api',
  getDownloadUrl: async (txn) =>
    process.env.PRODUCT_DOWNLOAD_URL || txn?.metadata?.downloadUrl || null,
});

// Déclare chez AfriPay:
//   https://TON-API/api/payment/webhook/afripay
module.exports = app;
