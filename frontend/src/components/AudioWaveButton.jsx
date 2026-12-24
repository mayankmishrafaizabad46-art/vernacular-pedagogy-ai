import React from 'react'
import { Volume2, Square } from 'lucide-react'

export default function AudioWaveButton({ playing, onClick, label = 'Listen Aloud', size = 'md' }) {
  const pad = size === 'sm' ? 'px-3 py-1.5 text-xs' : 'px-4 py-2.5 text-sm'
  return (
    <button
      type="button"
      onClick={onClick}
      className={`btn-bouncy btn-3d ${pad} rounded-2xl font-extrabold flex items-center gap-2 cursor-pointer whitespace-nowrap ${
        playing
          ? 'bg-rose-500 text-white shadow-rose-200'
          : 'bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-600 hover:to-teal-600 text-white'
      }`}
    >
      {playing ? (
        <>
          <div className="flex items-end gap-0.5 h-4">
            <span className="w-1 h-4 bg-white rounded-full wave-bar" style={{ animationDelay: '0ms' }} />
            <span className="w-1 h-3 bg-white rounded-full wave-bar" style={{ animationDelay: '150ms' }} />
            <span className="w-1 h-4 bg-white rounded-full wave-bar" style={{ animationDelay: '300ms' }} />
          </div>
          <Square className="w-3.5 h-3.5 fill-white" />
          <span>Stop</span>
        </>
      ) : (
        <>
          <Volume2 className={size === 'sm' ? 'w-3.5 h-3.5' : 'w-4 h-4'} />
          <span>{label}</span>
        </>
      )}
    </button>
  )
}
