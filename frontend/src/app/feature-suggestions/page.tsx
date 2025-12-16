'use client';

import { Suspense, useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { featureSuggestionsApi, authApi } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Plus, ThumbsUp, ThumbsDown, Trash2 } from 'lucide-react';

interface FeatureSuggestion {
  id: number;
  title: string;
  description: string | null;
  created_by: number;
  created_by_label: string;
  upvotes: number;
  downvotes: number;
  total_votes: number;
  user_vote: 'up' | 'down' | null;
  created_at: string;
}

function FeatureSuggestionsContent() {
  const router = useRouter();

  const [suggestions, setSuggestions] = useState<FeatureSuggestion[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [currentUserId, setCurrentUserId] = useState<number | null>(null);

  // Create suggestion dialog state
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [createTitle, setCreateTitle] = useState('');
  const [createDescription, setCreateDescription] = useState('');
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

        // Fetch current user to get ID
        const currentUser = await authApi.getMe();
        setCurrentUserId(currentUser.id);

        const suggestionsData = await featureSuggestionsApi.getAll();
        setSuggestions(suggestionsData);
      } catch (err: any) {
        if (err.response?.status === 401) {
          localStorage.removeItem('token');
          router.push('/');
        } else {
          setError(err.response?.data?.detail || 'Failed to fetch suggestions');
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

  const handleCreateSuggestion = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreateError('');
    setCreateLoading(true);

    try {
      await featureSuggestionsApi.create({
        title: createTitle,
        description: createDescription || undefined,
      });

      // Reset form and close dialog
      setCreateTitle('');
      setCreateDescription('');
      setIsCreateDialogOpen(false);

      // Refresh suggestions list
      const suggestionsData = await featureSuggestionsApi.getAll();
      setSuggestions(suggestionsData);
    } catch (err: any) {
      setCreateError(err.response?.data?.detail || 'Failed to create suggestion');
    } finally {
      setCreateLoading(false);
    }
  };

  const handleVote = async (suggestionId: number, voteType: 'up' | 'down') => {
    try {
      const suggestion = suggestions.find(s => s.id === suggestionId);
      if (!suggestion) return;

      // If clicking the same vote type, remove vote
      if (suggestion.user_vote === voteType) {
        await featureSuggestionsApi.removeVote(suggestionId);
      } else {
        await featureSuggestionsApi.vote(suggestionId, voteType);
      }

      // Refresh suggestions list
      const suggestionsData = await featureSuggestionsApi.getAll();
      setSuggestions(suggestionsData);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to vote');
    }
  };

  const handleDelete = async (suggestionId: number) => {
    if (!confirm('Are you sure you want to delete this suggestion?')) {
      return;
    }

    try {
      await featureSuggestionsApi.delete(suggestionId);
      // Refresh suggestions list
      const suggestionsData = await featureSuggestionsApi.getAll();
      setSuggestions(suggestionsData);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to delete suggestion');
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
            <h1 className="text-xl font-semibold">Feature Suggestions</h1>
            <div className="flex gap-4">
              <Button
                variant="outline"
                onClick={() => router.push('/entities')}
              >
                Entities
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

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Card className="mb-6">
          <CardHeader>
            <div className="flex justify-between items-start">
              <div>
                <CardTitle>Feature Suggestions</CardTitle>
                <CardDescription>
                  Share your ideas and vote on features you'd like to see
                </CardDescription>
              </div>
              <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
                <DialogTrigger asChild>
                  <Button>
                    <Plus className="mr-2 h-4 w-4" />
                    New Suggestion
                  </Button>
                </DialogTrigger>
                <DialogContent>
                  <DialogHeader>
                    <DialogTitle>Create Feature Suggestion</DialogTitle>
                    <DialogDescription>
                      Share your idea for a new feature
                    </DialogDescription>
                  </DialogHeader>
                  <form onSubmit={handleCreateSuggestion}>
                    <div className="space-y-4 py-4">
                      <div className="space-y-2">
                        <Label htmlFor="title">Title *</Label>
                        <Input
                          id="title"
                          placeholder="e.g., Add export to CSV for entity list"
                          value={createTitle}
                          onChange={(e) => setCreateTitle(e.target.value)}
                          required
                        />
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="description">Description</Label>
                        <Input
                          id="description"
                          placeholder="Optional description..."
                          value={createDescription}
                          onChange={(e) => setCreateDescription(e.target.value)}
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
                        {createLoading ? 'Creating...' : 'Create Suggestion'}
                      </Button>
                    </DialogFooter>
                  </form>
                </DialogContent>
              </Dialog>
            </div>
          </CardHeader>
        </Card>

        {error && (
          <div className="bg-destructive/15 text-destructive px-4 py-3 rounded-md mb-4 text-sm">
            {error}
          </div>
        )}

        <div className="space-y-4">
          {suggestions.map((suggestion) => (
            <Card key={suggestion.id}>
              <CardHeader>
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <CardTitle className="text-lg">{suggestion.title}</CardTitle>
                    {suggestion.description && (
                      <CardDescription className="mt-2">
                        {suggestion.description}
                      </CardDescription>
                    )}
                    <div className="mt-2 text-sm text-muted-foreground">
                      by {suggestion.created_by_label} • {new Date(suggestion.created_at).toLocaleDateString()}
                    </div>
                  </div>
                  {currentUserId && suggestion.created_by === currentUserId && (
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => handleDelete(suggestion.id)}
                      className="text-destructive hover:text-destructive"
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  )}
                </div>
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-4">
                  <div className="flex items-center gap-2">
                    <Button
                      variant={suggestion.user_vote === 'up' ? 'default' : 'outline'}
                      size="sm"
                      onClick={() => handleVote(suggestion.id, 'up')}
                    >
                      <ThumbsUp className="h-4 w-4 mr-1" />
                      {suggestion.upvotes}
                    </Button>
                    <Button
                      variant={suggestion.user_vote === 'down' ? 'default' : 'outline'}
                      size="sm"
                      onClick={() => handleVote(suggestion.id, 'down')}
                    >
                      <ThumbsDown className="h-4 w-4 mr-1" />
                      {suggestion.downvotes}
                    </Button>
                  </div>
                  <div className="text-sm font-medium">
                    Total: {suggestion.total_votes > 0 ? '+' : ''}{suggestion.total_votes}
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {suggestions.length === 0 && !error && (
          <Card>
            <CardContent className="py-8 text-center text-muted-foreground">
              No suggestions yet. Be the first to share an idea!
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}

export default function FeatureSuggestionsPage() {
  return (
    <Suspense fallback={
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-lg">Loading...</div>
      </div>
    }>
      <FeatureSuggestionsContent />
    </Suspense>
  );
}

