'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';

export default function PartnersPage() {
  const router = useRouter();

  useEffect(() => {
    // Redirect to entities page since users now have direct access to their partner's entities
    router.push('/entities');
  }, [router]);

  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="text-lg">Redirecting...</div>
    </div>
  );
}
