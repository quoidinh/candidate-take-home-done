'use client';

import { Suspense, useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { entitiesApi } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Plus } from 'lucide-react';

interface Entity {
  id: number;
  partner_id: number;
  entity_name: string;
  registration_number: string;
  created_at: string;
}

function EntitiesContent() {
  const router = useRouter();

  const [entities, setEntities] = useState<Entity[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Create entity dialog state
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [createEntityName, setCreateEntityName] = useState('');
  const [createRegistrationNumber, setCreateRegistrationNumber] = useState('');
  const [createLoading, setCreateLoading] = useState(false);
  const [createError, setCreateError] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      try {
        const token = localStorage.getItem('token');
        if (!token) {
          router.push('/');
          return;
        }

        // Fetch entities for the current user's partner
        const entitiesData = await entitiesApi.getAll();
        setEntities(entitiesData);
      } catch (err: any) {
        if (err.response?.status === 401) {
          localStorage.removeItem('token');
          router.push('/');
        } else {
          setError(err.response?.data?.detail || 'Failed to fetch data');
        }
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [router]);

  const handleLogout = () => {
    localStorage.removeItem('token');
    router.push('/');
  };

  const handleCreateEntity = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreateError('');
    setCreateLoading(true);

    try {
      await entitiesApi.create({
        entity_name: createEntityName,
        registration_number: createRegistrationNumber,
      });

      // Reset form and close dialog
      setCreateEntityName('');
      setCreateRegistrationNumber('');
      setIsCreateDialogOpen(false);

      // Refresh entities list
      const entitiesData = await entitiesApi.getAll();
      setEntities(entitiesData);
    } catch (err: any) {
      setCreateError(err.response?.data?.detail || 'Failed to create entity');
    } finally {
      setCreateLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-lg">Loading...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-muted/40">
      <nav className="border-b bg-background">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16 items-center">
            <h1 className="text-xl font-semibold">Entity Management</h1>
            <div className="flex gap-4">
              <Button
                variant="outline"
                onClick={() => router.push('/feature-suggestions')}
              >
                Feature Suggestions
              </Button>
              <Button
                variant="destructive"
                onClick={handleLogout}
              >
                Logout
              </Button>
            </div>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Card>
          <CardHeader>
            <div className="flex justify-between items-start">
              <div>
                <CardTitle>Entities</CardTitle>
                <CardDescription>View and manage your client entities</CardDescription>
              </div>
              <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
                <DialogTrigger asChild>
                  <Button>
                    <Plus className="mr-2 h-4 w-4" />
                    Create Entity
                  </Button>
                </DialogTrigger>
                <DialogContent>
                  <DialogHeader>
                    <DialogTitle>Create New Entity</DialogTitle>
                    <DialogDescription>
                      Add a new client entity to your partner account
                    </DialogDescription>
                  </DialogHeader>
                  <form onSubmit={handleCreateEntity}>
                    <div className="space-y-4 py-4">
                      <div className="space-y-2">
                        <Label htmlFor="entity-name">Entity Name *</Label>
                        <Input
                          id="entity-name"
                          placeholder="e.g., ABC Corporation"
                          value={createEntityName}
                          onChange={(e) => setCreateEntityName(e.target.value)}
                          required
                        />
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="registration-number">Registration Number *</Label>
                        <Input
                          id="registration-number"
                          placeholder="e.g., 123456789"
                          value={createRegistrationNumber}
                          onChange={(e) => setCreateRegistrationNumber(e.target.value)}
                          required
                        />
                      </div>
                      {createError && (
                        <div className="text-sm text-destructive">{createError}</div>
                      )}
                    </div>
                    <DialogFooter>
                      <Button
                        type="button"
                        variant="outline"
                        onClick={() => setIsCreateDialogOpen(false)}
                        disabled={createLoading}
                      >
                        Cancel
                      </Button>
                      <Button type="submit" disabled={createLoading}>
                        {createLoading ? 'Creating...' : 'Create Entity'}
                      </Button>
                    </DialogFooter>
                  </form>
                </DialogContent>
              </Dialog>
            </div>
          </CardHeader>
          <CardContent>
            {error && (
              <div className="bg-destructive/15 text-destructive px-4 py-3 rounded-md mb-4 text-sm">
                {error}
              </div>
            )}

            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>ID</TableHead>
                  <TableHead>Entity Name</TableHead>
                  <TableHead>Registration Number</TableHead>
                  <TableHead>Created At</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {entities.map((entity) => (
                  <TableRow key={entity.id}>
                    <TableCell>{entity.id}</TableCell>
                    <TableCell className="font-medium">{entity.entity_name}</TableCell>
                    <TableCell>{entity.registration_number}</TableCell>
                    <TableCell>{new Date(entity.created_at).toLocaleDateString()}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>

            {entities.length === 0 && !error && (
              <div className="text-center py-8 text-muted-foreground">
                No entities found. Create your first entity to get started!
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

export default function EntitiesPage() {
  return (
    <Suspense fallback={
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-lg">Loading...</div>
      </div>
    }>
      <EntitiesContent />
    </Suspense>
  );
}
