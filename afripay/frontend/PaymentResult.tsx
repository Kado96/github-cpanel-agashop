import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';

/**
 * Écran post-checkout : attend le callback AfriPay via polling.
 * Confirmation LumiCash / EcoCash / Bancobu = sur le téléphone (pas d'OTP maison).
 */
export interface AfriPayPaymentResultProps {
  apiBaseUrl?: string;
  successPath?: string;
  failPath?: string;
  pollIntervalMs?: number;
  maxPolls?: number;
}

export const AfriPayPaymentResult: React.FC<AfriPayPaymentResultProps> = ({
  apiBaseUrl = '/api',
  successPath = '/paiement/succes',
  failPath = '/paiement/echec',
  pollIntervalMs = 5000,
  maxPolls = 120,
}) => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [status, setStatus] = useState<'polling' | 'success' | 'failure' | 'timeout'>('polling');
  const [message, setMessage] = useState('Confirmez le paiement sur votre téléphone…');
  const [paymentMethod, setPaymentMethod] = useState<string | null>(null);

  const txnId =
    searchParams.get('token') ||
    searchParams.get('client_token') ||
    searchParams.get('txnId') ||
    localStorage.getItem('pending_txn_id');

  useEffect(() => {
    if (!txnId) {
      setStatus('failure');
      setMessage('Identifiant de transaction introuvable.');
      return;
    }

    let done = false;
    let count = 0;

    const check = async () => {
      if (done) return true;
      try {
        const res = await fetch(`${apiBaseUrl.replace(/\/$/, '')}/payment/${txnId}/status`);
        const data = await res.json();
        if (data.paymentMethod) setPaymentMethod(String(data.paymentMethod));

        if (['SUCCESS', 'COMPLETED'].includes(String(data.status || '').toUpperCase())) {
          done = true;
          setStatus('success');
          setMessage('Paiement validé.');
          if (data.downloadUrl) localStorage.setItem('afripay_download_url', data.downloadUrl);
          localStorage.removeItem('pending_txn_id');
          setTimeout(
            () =>
              navigate(successPath, {
                state: { txnId, downloadUrl: data.downloadUrl, paymentMethod: data.paymentMethod },
              }),
            1500
          );
          return true;
        }

        if (['FAILED', 'CANCELLED'].includes(String(data.status || '').toUpperCase())) {
          done = true;
          setStatus('failure');
          setMessage(
            data.message ||
              'Paiement refusé / annulé (refus téléphone ou solde insuffisant).'
          );
          setTimeout(() => navigate(failPath), 2000);
          return true;
        }
      } catch {
        /* retry */
      }
      return false;
    };

    const timer = setInterval(async () => {
      if (await check()) {
        clearInterval(timer);
        return;
      }
      count += 1;
      if (count >= maxPolls && !done) {
        clearInterval(timer);
        setStatus('timeout');
        setMessage('Délai dépassé. Si vous avez confirmé sur le téléphone, réessayez plus tard.');
      }
    }, pollIntervalMs);

    check();
    return () => clearInterval(timer);
  }, [txnId, apiBaseUrl, successPath, failPath, pollIntervalMs, maxPolls, navigate]);

  return (
    <div style={{ maxWidth: 480, margin: '2rem auto', padding: 24, fontFamily: 'system-ui' }}>
      <h1 style={{ fontSize: 22 }}>
        {status === 'polling' && 'Confirmez sur votre téléphone…'}
        {status === 'success' && 'Paiement validé'}
        {status === 'failure' && 'Paiement non abouti'}
        {status === 'timeout' && 'Délai dépassé'}
      </h1>
      <p style={{ color: '#555', lineHeight: 1.5 }}>{message}</p>
      {paymentMethod && <p style={{ fontSize: 13 }}>Moyen : {paymentMethod}</p>}
      {status === 'polling' && (
        <ul style={{ fontSize: 13, color: '#666', lineHeight: 1.6 }}>
          <li>
            <b>LumiCash</b> — notification / *163# → approuver → PIN
          </li>
          <li>
            <b>EcoCash</b> — *444# ou push → PIN
          </li>
          <li>
            <b>Bancobu / carte</b> — OTP ou app banque → accepter / refuser
          </li>
        </ul>
      )}
      <p style={{ fontSize: 11, color: '#999' }}>Réf: {txnId}</p>
    </div>
  );
};

export default AfriPayPaymentResult;
