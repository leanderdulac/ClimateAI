import type { ReactNode } from 'react';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';

import { useTokenizationStore } from '@/store/useTokenizationStore';

import { ParametricSimulator } from './ParametricSimulator';

vi.mock('recharts', () => ({
    ResponsiveContainer: ({ children }: { children?: ReactNode }) => <div>{children}</div>,
    BarChart: ({ children }: { children?: ReactNode }) => <div>{children}</div>,
    LineChart: ({ children }: { children?: ReactNode }) => <div>{children}</div>,
    Bar: () => null,
    Line: () => null,
    XAxis: () => null,
    YAxis: () => null,
    CartesianGrid: () => null,
    Tooltip: () => null,
    Legend: () => null,
}));

const silentHistory = {
    contract_summary: 'max_3day',
    metrics: {
        AAL: 0,
        p_positive: 0,
        years_used: 30,
        trigger_events: 0,
        maximum_ignorance_p: 1 - 2 ** (-1 / 30),
        p_positive_floored: 1 - 2 ** (-1 / 30),
    },
    risk_metrics: { VaR_95: 0, TVaR_95: 0, VaR_99: 0, TVaR_99: 0 },
    pricing: {
        technical_rate: 0,
        commercial_rate: 0,
        commercial_premium: 0,
        breakdown: {},
    },
    ep_curve: { prob_exceedance: [50], loss: [0] },
    payouts_history: [],
};

function renderSimulator() {
    return render(
        <MemoryRouter>
            <ParametricSimulator />
        </MemoryRouter>
    );
}

describe('ParametricSimulator frequency floor', () => {
    beforeEach(() => {
        useTokenizationStore.getState().clearPendingTokenizationData();
    });

    it('shows the empirical frequency and the Taleb floor without changing premium', async () => {
        vi.stubGlobal(
            'fetch',
            vi.fn().mockResolvedValue({
                ok: true,
                json: async () => silentHistory,
            })
        );

        renderSimulator();
        fireEvent.click(screen.getByRole('button', { name: 'Rodar Simulação Atuarial' }));

        expect(await screen.findByText('Piso ignorância máxima')).toBeInTheDocument();
        expect(screen.getByText('Prob. Pagamento').parentElement).toHaveTextContent('0,00%');
        expect(screen.getByText('Piso ignorância máxima').parentElement).toHaveTextContent('2,28%');
        expect(screen.getByText('Frequência com piso').parentElement).toHaveTextContent('2,28%');
        expect(screen.getByText('Perda Média (AAL)').parentElement).toHaveTextContent(/0,00/);
        expect(screen.getByText('Prêmio Comercial:').parentElement).toHaveTextContent(/0,00/);
        expect(
            screen.getByText(/Não altera AAL, prêmio, curva EP nem VaR/)
        ).toBeInTheDocument();

        fireEvent.click(screen.getByRole('button', { name: 'Tokenizar esta Apólice' }));
        expect(useTokenizationStore.getState().pendingTokenizationData?.probabilidade).toBe('0.00');
    });

    it('leaves the screen unchanged when the payload has no floor', async () => {
        vi.stubGlobal(
            'fetch',
            vi.fn().mockResolvedValue({
                ok: true,
                json: async () => ({
                    ...silentHistory,
                    metrics: {
                        AAL: 1000,
                        p_positive: 0.25,
                        years_used: silentHistory.metrics.years_used,
                    },
                    pricing: { ...silentHistory.pricing, commercial_premium: 4000 },
                }),
            })
        );

        renderSimulator();
        fireEvent.click(screen.getByRole('button', { name: 'Rodar Simulação Atuarial' }));

        expect(await screen.findByText('Prob. Pagamento')).toBeInTheDocument();
        expect(screen.getByText('Prob. Pagamento').parentElement).toHaveTextContent('25,00%');
        expect(screen.queryByText('Piso ignorância máxima')).not.toBeInTheDocument();
        expect(screen.queryByText('Frequência com piso')).not.toBeInTheDocument();
    });
});
