import { ArrowLeft, Eye, EyeOff, FlaskConical } from 'lucide-react';
import { useState } from 'react';
import type { FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Navbar } from '../components/layout/Navbar';
import { Alert } from '../components/ui/Alert';
import { Card } from '../components/ui/Card';
import { FormField } from '../components/ui/FormField';
import { api } from '../services/api';

interface FormValues {
  fullName: string;
  email: string;
  institutionName: string;
  department: string;
  researchArea: string;
  password: string;
  confirmPassword: string;
}

type FormErrors = Partial<Record<keyof FormValues, string>>;

const INITIAL_VALUES: FormValues = {
  fullName: '',
  email: '',
  institutionName: '',
  department: '',
  researchArea: '',
  password: '',
  confirmPassword: '',
};

export function ResearcherRegisterPage() {
  const navigate = useNavigate();
  const [values, setValues] = useState<FormValues>(INITIAL_VALUES);
  const [errors, setErrors] = useState<FormErrors>({});
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [serverError, setServerError] = useState<string | null>(null);

  const updateField = (field: keyof FormValues, value: string) => {
    setValues((prev) => ({ ...prev, [field]: value }));
    if (errors[field]) {
      setErrors((prev) => ({ ...prev, [field]: undefined }));
    }
  };

  const validate = (): FormErrors => {
    const next: FormErrors = {};
    if (!values.fullName.trim()) next.fullName = 'Full name is required.';
    if (!values.email.trim()) {
      next.email = 'Email address is required.';
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(values.email.trim())) {
      next.email = 'Enter a valid email address.';
    }
    if (!values.institutionName.trim()) next.institutionName = 'Institution name is required.';
    if (!values.department.trim()) next.department = 'Department is required.';
    if (!values.researchArea.trim()) next.researchArea = 'Research area is required.';
    if (!values.password) {
      next.password = 'Password is required.';
    } else if (values.password.length < 8) {
      next.password = 'Password must be at least 8 characters.';
    }
    if (!values.confirmPassword) {
      next.confirmPassword = 'Please confirm your password.';
    } else if (values.password !== values.confirmPassword) {
      next.confirmPassword = 'Passwords do not match.';
    }
    return next;
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setServerError(null);
    const nextErrors = validate();
    if (Object.keys(nextErrors).length > 0) {
      setErrors(nextErrors);
      return;
    }

    setSubmitting(true);
    try {
      await api.registerResearcher(values);
      navigate('/researcher/dashboard');
    } catch (err) {
      setServerError(err instanceof Error ? err.message : 'Registration failed.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50/60">
      <Navbar
        modeBadge={{ label: 'Researcher Portal', tone: 'purple' }}
        rightActions={
          <Link
            to="/"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Home
          </Link>
        }
      />

      <main className="mx-auto max-w-xl px-4 py-10 sm:px-6">
        <Card className="p-6 sm:p-8">
          <div className="mb-6 flex items-start gap-3">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-purple-50 text-purple-600">
              <FlaskConical className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-slate-900">Researcher Registration</h1>
              <p className="mt-1 text-sm text-slate-600">
                Create a Researcher Mode profile to access the literature analysis workspace.
              </p>
            </div>
          </div>

          <Alert
            variant="info"
            message="Phase 1 mock authentication: form data is validated and stored locally in your browser session only. Do not use a real password."
            className="mb-5"
          />

          {serverError && (
            <Alert
              variant="error"
              message={serverError}
              onDismiss={() => setServerError(null)}
              className="mb-5"
            />
          )}

          <form onSubmit={(e) => void handleSubmit(e)} noValidate className="space-y-4">
            <FormField
              label="Full Name"
              name="fullName"
              placeholder="Dr. Ananya Rao"
              required
              value={values.fullName}
              onChange={(e) => updateField('fullName', e.target.value)}
              error={errors.fullName}
            />

            <FormField
              label="Email"
              name="email"
              type="email"
              placeholder="ananya.rao@university.edu"
              required
              value={values.email}
              onChange={(e) => updateField('email', e.target.value)}
              error={errors.email}
            />

            <div className="grid gap-4 sm:grid-cols-2">
              <FormField
                label="Institution Name"
                name="institutionName"
                placeholder="State Institute of Technology"
                required
                value={values.institutionName}
                onChange={(e) => updateField('institutionName', e.target.value)}
                error={errors.institutionName}
              />

              <FormField
                label="Department"
                name="department"
                placeholder="Computer Science"
                required
                value={values.department}
                onChange={(e) => updateField('department', e.target.value)}
                error={errors.department}
              />
            </div>

            <FormField
              label="Research Area"
              name="researchArea"
              placeholder="Natural Language Processing, Information Retrieval"
              required
              value={values.researchArea}
              onChange={(e) => updateField('researchArea', e.target.value)}
              error={errors.researchArea}
            />

            <div className="grid gap-4 sm:grid-cols-2">
              <FormField
                label="Password"
                name="password"
                type={showPassword ? 'text' : 'password'}
                placeholder="Min. 8 characters"
                required
                value={values.password}
                onChange={(e) => updateField('password', e.target.value)}
                error={errors.password}
                rightSlot={
                  <button
                    type="button"
                    onClick={() => setShowPassword((prev) => !prev)}
                    className="text-slate-400 hover:text-slate-600"
                    aria-label={showPassword ? 'Hide password' : 'Show password'}
                  >
                    {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                }
              />

              <FormField
                label="Confirm Password"
                name="confirmPassword"
                type={showPassword ? 'text' : 'password'}
                placeholder="Re-enter password"
                required
                value={values.confirmPassword}
                onChange={(e) => updateField('confirmPassword', e.target.value)}
                error={errors.confirmPassword}
              />
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="mt-2 w-full rounded-xl bg-purple-600 px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-purple-700 disabled:opacity-60"
            >
              {submitting ? 'Creating demo profile...' : 'Create Researcher Account'}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-slate-600">
            Already have an account?{' '}
            <Link to="/researcher/login" className="font-semibold text-purple-700 hover:underline">
              Sign in here
            </Link>
          </p>
        </Card>
      </main>
    </div>
  );
}
