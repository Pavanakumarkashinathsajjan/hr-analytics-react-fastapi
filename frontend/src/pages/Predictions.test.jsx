/**
 * Unit tests for Predictions.jsx
 *
 * Covers:
 *  1. Form renders exactly ONE overall_engagement_score slider
 *  2. Train button calls api.post /predictions/train
 *  3. Predict button calls api.post /predictions/predict with correct shape
 *  4. Result panel shows probability, prediction, and risk level after prediction
 *  5. Error alert shown when api call fails (model not trained)
 */

import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { vi, describe, it, expect, beforeEach } from 'vitest'

// --- Mock api client ---
vi.mock('../api/client', () => ({
    default: {
        post: vi.fn(),
    },
}))

import api from '../api/client'
import Predictions from './Predictions'

const MOCK_METRICS = {
    accuracy: 0.87,
    roc_auc: 0.9123,
    cv_auc_mean: 0.9011,
    feature_importance: [
        { feature: 'tenure_years', coefficient: 0.45 },
        { feature: 'job_satisfaction', coefficient: -0.38 },
    ],
    roc_curve: [
        { fpr: 0, tpr: 0 },
        { fpr: 0.1, tpr: 0.8 },
        { fpr: 1, tpr: 1 },
    ],
}

const MOCK_PREDICT_RESULT = {
    probability: 0.75,
    prediction: true,
    risk_level: 'High',
}

// ────────────────────────────────────────────────────────────
// 1. Slider uniqueness
// ────────────────────────────────────────────────────────────
describe('Predictions form slider uniqueness', () => {
    beforeEach(() => {
        vi.clearAllMocks()
        api.post.mockResolvedValue({ data: MOCK_METRICS })
    })

    it('renders exactly ONE overall_engagement_score range slider', () => {
        render(<Predictions />)
        const sliders = document.querySelectorAll('input[type="range"][name="overall_engagement_score"]')
        expect(sliders).toHaveLength(1)
    })

    it('overall_engagement_score slider has min=0 and max=100', () => {
        render(<Predictions />)
        const slider = document.querySelector('input[type="range"][name="overall_engagement_score"]')
        expect(slider).not.toBeNull()
        expect(slider.min).toBe('0')
        expect(slider.max).toBe('100')
    })
})

// ────────────────────────────────────────────────────────────
// 2. Train button
// ────────────────────────────────────────────────────────────
describe('Train Model', () => {
    beforeEach(() => {
        vi.clearAllMocks()
    })

    it('calls api.post /predictions/train on click', async () => {
        api.post.mockResolvedValueOnce({ data: { metrics: MOCK_METRICS } })

        const user = userEvent.setup()
        render(<Predictions />)

        await user.click(screen.getByRole('button', { name: /Train Model/i }))

        expect(api.post).toHaveBeenCalledWith('/predictions/train')
    })

    it('shows success alert after training', async () => {
        api.post.mockResolvedValueOnce({ data: { metrics: MOCK_METRICS } })

        const user = userEvent.setup()
        render(<Predictions />)

        await user.click(screen.getByRole('button', { name: /Train Model/i }))

        await waitFor(() => {
            const alert = document.querySelector('.alert-success')
            expect(alert).not.toBeNull()
            expect(alert.textContent).toMatch(/Model trained successfully/i)
        })
    })

    it('shows error alert when training fails', async () => {
        api.post.mockRejectedValueOnce({
            response: { data: { detail: 'Insufficient training data' } },
        })

        const user = userEvent.setup()
        render(<Predictions />)

        await user.click(screen.getByRole('button', { name: /Train Model/i }))

        await waitFor(() => {
            const alert = document.querySelector('.alert-danger')
            expect(alert).not.toBeNull()
            expect(alert.textContent).toMatch(/Insufficient training data/)
        })
    })

    it('renders accuracy metric card after train', async () => {
        api.post.mockResolvedValueOnce({ data: { metrics: MOCK_METRICS } })

        const user = userEvent.setup()
        render(<Predictions />)

        await user.click(screen.getByRole('button', { name: /Train Model/i }))

        await waitFor(() => {
            expect(screen.getByText('Accuracy')).toBeInTheDocument()
            expect(screen.getByText('87.0%')).toBeInTheDocument()
        })
    })
})

// ────────────────────────────────────────────────────────────
// 3 & 4. Predict button
// ────────────────────────────────────────────────────────────
describe('Predict Churn', () => {
    beforeEach(() => {
        vi.clearAllMocks()
    })

    it('calls api.post /predictions/predict with overall_engagement_score in payload', async () => {
        api.post.mockResolvedValueOnce({ data: MOCK_PREDICT_RESULT })

        const user = userEvent.setup()
        render(<Predictions />)

        await user.click(screen.getByRole('button', { name: /Predict Churn Probability/i }))

        expect(api.post).toHaveBeenCalledWith(
            '/predictions/predict',
            expect.objectContaining({ overall_engagement_score: expect.any(Number) })
        )
    })

    it('displays probability, prediction, and risk_level after successful prediction', async () => {
        api.post.mockResolvedValueOnce({ data: MOCK_PREDICT_RESULT })

        const user = userEvent.setup()
        render(<Predictions />)

        await user.click(screen.getByRole('button', { name: /Predict Churn Probability/i }))

        await waitFor(() => {
            expect(screen.getByText('Churn Probability')).toBeInTheDocument()
            expect(screen.getByText('75.0%')).toBeInTheDocument()
            expect(screen.getByText('Will Exit')).toBeInTheDocument()
            expect(screen.getByText('High')).toBeInTheDocument()
        })
    })

    it('shows error alert when prediction fails (model not trained)', async () => {
        api.post.mockRejectedValueOnce({
            response: { data: { detail: 'Prediction failed. Train model first.' } },
        })

        const user = userEvent.setup()
        render(<Predictions />)

        await user.click(screen.getByRole('button', { name: /Predict Churn Probability/i }))

        await waitFor(() => {
            const alert = document.querySelector('.alert-danger')
            expect(alert).not.toBeNull()
            expect(alert.textContent).toMatch(/Train model first/i)
        })
    })
})
