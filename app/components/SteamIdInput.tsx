/**
 * Steam ID input form component
 */

'use client';

import { useState, FormEvent } from 'react';

interface Props {
  onSubmit: (steamIds: string[]) => void;
  loading: boolean;
}

export default function SteamIdInput({ onSubmit, loading }: Props) {
  const [steamIds, setSteamIds] = useState<string[]>(['', '', '', '', '']);
  const [errors, setErrors] = useState<string[]>(['', '', '', '', '']);

  const handleChange = (index: number, value: string) => {
    const newSteamIds = [...steamIds];
    newSteamIds[index] = value.trim();
    setSteamIds(newSteamIds);

    // Clear error for this field
    const newErrors = [...errors];
    newErrors[index] = '';
    setErrors(newErrors);
  };

  const validateInput = (): boolean => {
    const newErrors: string[] = ['', '', '', '', ''];
    let isValid = true;

    steamIds.forEach((id, index) => {
      if (!id || id.trim().length === 0) {
        newErrors[index] = 'Required';
        isValid = false;
      } else if (!/^\d+$/.test(id)) {
        newErrors[index] = 'Must be numeric';
        isValid = false;
      } else if (!id.startsWith('7656119')) {
        newErrors[index] = 'Invalid format';
        isValid = false;
      } else if (id.length !== 17) {
        newErrors[index] = 'Must be 17 digits';
        isValid = false;
      }
    });

    setErrors(newErrors);
    return isValid;
  };

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();

    if (validateInput()) {
      onSubmit(steamIds);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="w-full max-w-2xl mx-auto">
      <div className="bg-gray-900 rounded-lg shadow-lg p-6 border border-gray-800">
        <h2 className="text-xl font-bold mb-4 text-white">
          Enter 5 Steam IDs
        </h2>
        <p className="text-gray-400 text-sm mb-6">
          Enter SteamID64 format (17 digits starting with 7656119)
        </p>

        <div className="space-y-4">
          {steamIds.map((steamId, index) => (
            <div key={index}>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Player {index + 1}
              </label>
              <input
                type="text"
                value={steamId}
                onChange={(e) => handleChange(index, e.target.value)}
                disabled={loading}
                placeholder="76561198047011640"
                className={`w-full px-4 py-2 bg-gray-800 border rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-red-600 disabled:opacity-50 disabled:cursor-not-allowed ${
                  errors[index]
                    ? 'border-red-500'
                    : 'border-gray-700'
                }`}
              />
              {errors[index] && (
                <p className="text-red-500 text-sm mt-1">{errors[index]}</p>
              )}
            </div>
          ))}
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full mt-6 px-6 py-3 bg-red-600 hover:bg-red-700 text-white font-semibold rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? 'Fetching Hero Pools...' : 'Analyze Hero Pools'}
        </button>
      </div>
    </form>
  );
}
