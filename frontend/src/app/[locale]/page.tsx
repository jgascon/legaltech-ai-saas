import {useTranslations} from 'next-intl';
import FileUploader from "@/components/FileUploader";
import LanguageSwitcher from "@/components/LanguageSwitcher";

export default function Home() {
  const t = useTranslations('Dashboard');

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100 py-12 px-4">
      {/* Language Selector Container in the Upper Right Corner */}
      <div className="absolute top-6 right-6 z-50">
        <LanguageSwitcher />
      </div>

      <div className="max-w-4xl mx-auto text-center mb-12">
        <h1 className="text-4xl font-extrabold text-white">
          {t('title')} {/* Show the translated title */}
        </h1>
        <p className="mt-3 text-lg text-slate-400">
          {t('subtitle')}
        </p>
      </div>
      <FileUploader />
    </main>
  );
}


