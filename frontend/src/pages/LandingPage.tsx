import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  FlaskConical,
  Layers,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import { Navbar } from '../components/layout/Navbar';
import { Card } from '../components/ui/Card';

export function LandingPage() {
  return (
    <div className="min-h-screen bg-white text-slate-900">
      <Navbar
        rightActions={
          <div className="flex items-center gap-2">
            <Link
              to="/student"
              className="hidden rounded-lg px-3 py-1.5 text-sm font-medium text-slate-700 transition hover:bg-slate-100 sm:inline-flex"
            >
              Student Mode
            </Link>
            <Link
              to="/researcher/login"
              className="inline-flex items-center gap-1.5 rounded-lg bg-purple-600 px-3.5 py-1.5 text-sm font-semibold text-white shadow-xs transition hover:bg-purple-700"
            >
              Researcher Login
            </Link>
          </div>
        }
      />

      <main className="mx-auto max-w-6xl px-4 pb-20 pt-12 sm:px-6 sm:pt-16">
        <section className="mx-auto max-w-3xl text-center">
          <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-blue-200 bg-blue-50 px-3.5 py-1 text-xs font-semibold text-blue-700">
            <Sparkles className="h-3.5 w-3.5" />
            Academic Multi-Document Intelligence Platform
          </div>

          <h1 className="text-4xl font-bold tracking-tight text-slate-900 sm:text-5xl">
            Understand multiple documents with{' '}
            <span className="bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              clarity and rigor
            </span>
          </h1>

          <p className="mt-5 text-base leading-relaxed text-slate-600 sm:text-lg">
            Welcome to <strong>ScholaLens</strong> — one focused academic workspace built for
            two distinct workflows. Study faster with guided summaries and practice quizzes, or
            synthesize research papers into structured comparisons and gap analyses.
          </p>
        </section>

        <section className="mt-12 grid gap-6 md:grid-cols-2">
          <Card className="group flex flex-col justify-between p-7 transition hover:border-blue-300 hover:shadow-md">
            <div>
              <div className="flex items-center justify-between gap-4">
                <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-blue-50 text-blue-600">
                  <BookOpen className="h-6 w-6" />
                </div>
                <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">
                  Direct Access
                </span>
              </div>

              <h2 className="mt-5 text-2xl font-bold text-slate-900">Student Mode</h2>
              <p className="mt-2 text-sm leading-relaxed text-slate-600">
                Upload lecture slides, textbook chapters, and notes. Ask questions across your
                materials, review concise summaries, take MCQ quizzes, and follow a personalized
                revision plan.
              </p>

              <ul className="mt-5 space-y-2.5 text-sm text-slate-700">
                {[
                  'Document-grounded study chat & history',
                  'Instant topic summaries from uploaded files',
                  'Interactive MCQ quizzes with explanations',
                  'Learning progress & personalized revision list',
                ].map((feature) => (
                  <li key={feature} className="flex items-center gap-2.5">
                    <CheckCircle2 className="h-4 w-4 shrink-0 text-blue-600" />
                    <span>{feature}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="mt-8">
              <Link
                to="/student"
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700"
              >
                Open Student Mode
                <ArrowRight className="h-4 w-4 transition group-hover:translate-x-0.5" />
              </Link>
            </div>
          </Card>

          <Card className="group flex flex-col justify-between p-7 transition hover:border-purple-300 hover:shadow-md">
            <div>
              <div className="flex items-center justify-between gap-4">
                <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-purple-50 text-purple-600">
                  <FlaskConical className="h-6 w-6" />
                </div>
                <span className="rounded-full bg-purple-50 px-3 py-1 text-xs font-semibold text-purple-700">
                  Account Flow
                </span>
              </div>

              <h2 className="mt-5 text-2xl font-bold text-slate-900">Researcher Mode</h2>
              <p className="mt-2 text-sm leading-relaxed text-slate-600">
                Organize academic papers in a dedicated workspace. Compare methodologies and
                findings, inspect limitations, identify candidate research gaps, and export a
                literature survey table.
              </p>

              <ul className="mt-5 space-y-2.5 text-sm text-slate-700">
                {[
                  'Research chat with mock source citations',
                  'Methodology, findings & limitations comparison',
                  'Structured potential research gap analysis',
                  'Interactive literature survey matrix',
                ].map((feature) => (
                  <li key={feature} className="flex items-center gap-2.5">
                    <CheckCircle2 className="h-4 w-4 shrink-0 text-purple-600" />
                    <span>{feature}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="mt-8 space-y-2.5">
              <Link
                to="/researcher/login"
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-purple-600 px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-purple-700"
              >
                Continue to Researcher Portal
                <ArrowRight className="h-4 w-4 transition group-hover:translate-x-0.5" />
              </Link>
              <p className="text-center text-xs text-slate-500">
                New researcher?{' '}
                <Link
                  to="/researcher/register"
                  className="font-semibold text-purple-700 hover:underline"
                >
                  Create a demo profile
                </Link>
              </p>
            </div>
          </Card>
        </section>

        <section className="mt-14 grid gap-4 sm:grid-cols-3">
          {[
            {
              icon: <Layers className="h-5 w-5 text-blue-600" />,
              title: 'Multi-Document Ready',
              desc: 'Designed around selecting and comparing multiple uploaded files in one session.',
            },
            {
              icon: <ShieldCheck className="h-5 w-5 text-purple-600" />,
              title: 'FastAPI Adapter Layer',
              desc: 'Centralized API configuration and mock adapters make backend integration seamless.',
            },
            {
              icon: <Sparkles className="h-5 w-5 text-blue-600" />,
              title: 'Transparent Phase 1 Demo',
              desc: 'Simulated outputs are clearly labeled so mock data is never mistaken for live AI.',
            },
          ].map((item) => (
            <div
              key={item.title}
              className="rounded-2xl border border-slate-200 bg-slate-50/60 p-5"
            >
              <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-xl bg-white shadow-xs ring-1 ring-slate-200">
                {item.icon}
              </div>
              <h3 className="text-sm font-semibold text-slate-900">{item.title}</h3>
              <p className="mt-1 text-xs leading-relaxed text-slate-600">{item.desc}</p>
            </div>
          ))}
        </section>
      </main>
    </div>
  );
}
