import React, { useState } from 'react';

/**
 * Bouton universel AfriPay.
 * 1) POST /api/payment/initiate
 * 2) soumet un formulaire POST vers AfriPay checkout
 * Le choix LumiCash / EcoCash / Bancobu se fait sur AfriPay + confirmation téléphone.
 */
export interface AfriPayPaymentButtonProps {
  apiBaseUrl?: string; // ex: https://api.exemple.com/api
  email: string;
  amount: string | number;
  currency?: string;
  comment?: string;
  customerName?: string;
  phone?: string;
  mode?: 'single_product' | 'marketplace' | 'subscription';
  items?: Array<{ name: string; price: number | string; quantity?: number; vendorId?: string }>;
  metadata?: Record<string, unknown>;
  label?: string;
  className?: string;
  onError?: (message: string) => void;
  onInitiated?: (transactionId: string) => void;
}

export const AfriPayPaymentButton: React.FC<AfriPayPaymentButtonProps> = ({
  apiBaseUrl = '/api',
  email,
  amount,
  currency = 'BIF',
  comment,
  customerName,
  phone,
  mode = 'single_product',
  items,
  metadata,
  label,
  className = '',
  onError,
  onInitiated,
}) => {
  const [loading, setLoading] = useState(false);

  const handlePay = async () => {
    setLoading(true);
    try {
      const origin = typeof window !== 'undefined' ? window.location.origin : '';
      const res = await fetch(`${apiBaseUrl.replace(/\/$/, '')}/payment/initiate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({
          email,
          amount,
          currency,
          comment: comment || `Paiement AfriPay - ${email}`,
          customerName,
          phone,
          mode,
          items,
          metadata,
          returnUrl: `${origin}/paiement/resultat`,
          cancelUrl: `${origin}/paiement/echec`,
          backUrl: `${origin}/`,
        }),
      });

      const data = await res.json();
      if (!res.ok || !data.success || !data.redirectUrl || !data.checkoutFormData) {
        throw new Error(data.error || "Impossible d'initialiser le paiement AfriPay");
      }

      localStorage.setItem('pending_txn_id', data.transactionId);
      localStorage.setItem('pending_email', email);
      onInitiated?.(data.transactionId);

      const form = document.createElement('form');
      form.method = 'POST';
      form.action = data.redirectUrl;
      Object.entries(data.checkoutFormData as Record<string, string>).forEach(([key, value]) => {
        const input = document.createElement('input');
        input.type = 'hidden';
        input.name = key;
        input.value = value;
        form.appendChild(input);
      });
      document.body.appendChild(form);
      form.submit();
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Erreur paiement';
      onError?.(message);
      setLoading(false);
    }
  };

  return (
    <button type="button" disabled={loading || !email} onClick={handlePay} className={className}>
      {loading ? 'Redirection AfriPay…' : label || `Payer ${amount} ${currency}`}
    </button>
  );
};

export default AfriPayPaymentButton;
